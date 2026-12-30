"""Trim a fitted scroll surface to the places where it has a real sheet face.

    python trim_fit.py PAGE CENTRE_LINE.json OUT [--voxel-um 9.362] [--min-sq-in 0.1] [--step 4] [--thickness-below SLICE]

Needs Python 3.10+ with numpy, scipy and tifffile. No graphics card, no ink model, and no scan value is changed.

PAGE is one rendered page, as render_page.py writes it:
  geo.npz             P  (rows, cols, 3)  scan position of every page place on the fitted surface: x, y, slice
                      K  (rows, cols)     True where the page is valid
  layers/00..40.tif   scan values along the page normal, one voxel apart; layer 20 is the fitted surface, higher layers lie further out
CENTRE_LINE.json holds control_points with x, y, z along the scroll's middle, in scan voxels.

What it does
  1. Finds the sheet's face. Along each line of 29 layers (14 voxels each way) it looks for every place where dark, toward the scroll's middle,
     turns into bright, and takes the one nearest the fitted surface.
  2. Keeps a place only when at least 1.5 voxels of air lie behind that edge.
  3. Joins neighbouring places while the edge moves by no more than 0.4 of the page's middle sheet thickness. Both sides of a bigger jump are
     taken out, because there the surface has stepped onto another sheet.
  4. Drops pieces under --min-sq-in and writes the rest, moved from the fitted surface onto the measured face.

Written to OUT, a new folder
  x.tif y.tif z.tif   the trimmed surface (tifxyz), every --step-th place, -1 where nothing is kept
  label.tif           number of the piece each place belongs to, 0 for none
  offset.tif          how far the face lies from the fitted surface, in voxels; negative is toward the scroll's middle
  meta.json           tifxyz scale and bounds
  pieces.csv          each piece: area by page places and area in 3D, in square inches and square centimetres, and its slices

Limits: a piece is unbroken by the rule above, not proven to be one clean sheet. Pressed sheets with no air between them are dropped. A sheet
that two windings share is not taken off here, since one page is read at a time.
--thickness-below takes the middle sheet thickness only from slices under that number. We used 11328 on PHerc. 813, so that no setting came from
the part of the scroll that the prize rules reserve.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
import tifffile
from scipy.ndimage import find_objects, gaussian_filter, label

REACH, AIR, SHARE, CENTRE = 14, 1.5, 0.4, 20
CROSS = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])


def find_face(layers, K, band=140, block=280):
    """layers: 29 page layers, inward to outward. Returns the offset of the nearest inward-facing edge, whether air lies behind it, and the
    thickness of its sheet. The bright/dark line is set for each block of the page, halfway between its 5th and 70th percentile."""
    n, H, W = layers.shape
    off, air, thick = np.full((H, W), np.nan, np.float32), np.zeros((H, W), bool), np.full((H, W), np.nan, np.float32)
    idx = np.arange(n, dtype=np.int16)[:, None, None]
    upper = np.arange(1, n, dtype=np.float32)[:, None, None]
    for r0 in range(0, H, band):
        raw = layers[:, r0:r0 + band]
        rows = slice(r0, r0 + raw.shape[1])
        S = np.stack([gaussian_filter(a.astype(np.float32), 0.7) for a in raw])
        cut = np.full(raw.shape[1:], np.nan, np.float32)
        for c0 in range(0, W, block):
            some = np.s_[::2, ::2, c0:c0 + block:2]
            lit = S[some][raw[some] > 0]
            if lit.size >= 1000:
                cut[:, c0:c0 + block] = sum(np.percentile(lit, [5, 70])) / 2
        with np.errstate(invalid="ignore", divide="ignore"):
            bright = S >= cut
            at = lambda i: np.take_along_axis(S, np.clip(i, 0, n - 1).astype(np.int64)[None], 0)[0]
            edge = bright[1:] & ~bright[:-1]
            pos = upper - np.clip((S[1:] - cut) / np.maximum(S[1:] - S[:-1], 1e-6), 0, 1)
            far = np.where(edge, np.abs(pos - REACH), 99).astype(np.float32)
            j = far.argmin(0)
            have = np.take_along_axis(far, j[None], 0)[0] < 99
            p = np.take_along_axis(pos, j[None], 0)[0]
            below = np.where(bright & (idx < j[None]), idx, -1).max(0).astype(np.int16)          # the sheet on the other side of the air
            v1, v0 = at(below), at(below + 1)
            width = np.where(below >= 0, p - (below + np.clip((v1 - cut) / np.maximum(v1 - v0, 1e-6), 0, 1)), p + 1)
            end = np.where(~bright & (idx > j[None] + 1), idx, n).min(0).astype(np.int16)        # first dark layer beyond this sheet
            v1, v0 = at(end - 1), at(end)
            back = (end - 1) + np.clip((v1 - cut) / np.maximum(v1 - v0, 1e-6), 0, 1)
        off[rows] = np.where(have, p - REACH, np.nan)
        air[rows] = have & (width >= AIR)
        thick[rows] = np.where(have & (end < n), back - p, np.nan)
    off[~K], thick[~K], air[~K] = np.nan, np.nan, False
    return off.astype(np.float16).astype(np.float32), air, thick.astype(np.float16).astype(np.float32)


def join(keep, off, limit):
    """Number the pieces, largest first: neighbours are joined while the face steps no more than the limit."""
    H, W = keep.shape
    net = np.zeros((2 * H - 1, 2 * W - 1), bool)
    net[::2, ::2] = keep
    net[::2, 1::2] = keep[:, 1:] & keep[:, :-1] & (np.abs(off[:, 1:] - off[:, :-1]) <= limit)
    net[1::2, ::2] = keep[1:] & keep[:-1] & (np.abs(off[1:] - off[:-1]) <= limit)
    lab = label(net, CROSS)[0][::2, ::2].copy()
    lab[~keep] = 0
    return by_size(lab)


def by_size(lab):
    count = np.bincount(lab.ravel())
    count[0] = 0
    order = np.argsort(-count, kind="stable")[:int((count > 0).sum())]
    new = np.zeros(len(count), np.int32)
    new[order] = np.arange(1, len(order) + 1)
    return new[lab]


def cut_jumps(lab, off, limit, least):
    """Take out both sides of every jump inside a piece; keep the connected parts of at least `least` page places."""
    out, n = np.zeros(lab.shape, np.int32), 0
    count = np.bincount(lab.ravel())
    big = [k for k in range(1, len(count)) if count[k] >= least]
    boxes = find_objects(lab, max_label=max(big, default=0))
    for k in big:
        b = boxes[k - 1]
        m, a, jump = lab[b] == k, off[b], np.zeros(lab[b].shape, bool)
        ox = m[:, 1:] & m[:, :-1] & (np.abs(a[:, 1:] - a[:, :-1]) > limit)
        oy = m[1:] & m[:-1] & (np.abs(a[1:] - a[:-1]) > limit)
        jump[:, 1:] |= ox
        jump[:, :-1] |= ox
        jump[1:] |= oy
        jump[:-1] |= oy
        part = label(m & ~jump, CROSS)[0]
        size = np.bincount(part.ravel())
        for q in range(1, len(size)):
            if size[q] >= least:
                n += 1
                out[b][part == q] = n
    return by_size(out)


def normals(P, K, centre):
    """The page normal, one direction for the whole page, pointing away from the scroll's middle (the renderer's layer order)."""
    c = sorted(json.loads(Path(centre).read_text(encoding="utf-8-sig"))["control_points"], key=lambda t: t["z"])
    z, cx, cy = (np.array([t[k] for t in c], float) for k in "zxy")
    Q = np.where(K[..., None], P, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        n = np.cross(np.gradient(Q, axis=1), np.gradient(Q, axis=0))
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        out = (Q[..., 0] - np.interp(Q[..., 2], z, cx)) * n[..., 0] + (Q[..., 1] - np.interp(Q[..., 2], z, cy)) * n[..., 1]
    return n * (1 if (out > 0).sum() >= (out < 0).sum() else -1)


def area_3d(P, K, lab):
    """Area of each piece as the fitted surface lies in the scan, in voxels squared. A place at the page's rim takes its piece's mean."""
    boxes, area = find_objects(lab), [0.0]
    for k, b in enumerate(boxes, 1):
        r, c = (slice(max(s.start - 1, 0), s.stop + 1) for s in b)
        Q = np.where(K[r, c, None], P[r, c], np.nan)
        cell = np.linalg.norm(np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1)), axis=-1)[lab[r, c] == k]
        good = np.isfinite(cell)
        area.append(float(cell[good].sum() + (cell[good].mean() if good.any() else 1.0) * (~good).sum()))
    return np.array(area)


def trim(page, inch, min_sq_in, thickness_below=None):
    with np.load(Path(page) / "geo.npz") as g:
        P, K = g["P"], g["K"].astype(bool)
    layers = np.stack([tifffile.imread(Path(page) / "layers" / f"{i:02d}.tif") for i in range(CENTRE - REACH, CENTRE + REACH + 1)])
    if layers.shape[1:] != K.shape or P.shape[:2] != K.shape:
        raise ValueError("geo.npz and the layers do not have the same size")
    K &= np.isfinite(P).all(2)
    off, air, thick = find_face(layers, K)
    use = K if thickness_below is None else K & (P[..., 2] < thickness_below)
    if not np.isfinite(thick[use]).any():
        raise ValueError("no sheet with both edges in reach, so the page has no sheet thickness")
    limit = SHARE * float(np.nanmedian(thick[use]))
    first = join(K & np.isfinite(off) & air, off, limit)
    return P.astype(np.float64), K, off, limit, first, cut_jumps(first, off, limit, min_sq_in / inch ** 2)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page", type=Path)
    ap.add_argument("centre", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--voxel-um", type=float, default=9.362)
    ap.add_argument("--min-sq-in", type=float, default=0.1)
    ap.add_argument("--step", type=int, default=4)
    ap.add_argument("--thickness-below", type=float)
    a = ap.parse_args()
    if a.out.exists():
        raise SystemExit(f"{a.out} is already there; give a new folder")
    inch = a.voxel_um / 25400
    P, K, off, limit, _, lab = trim(a.page, inch, a.min_sq_in, a.thickness_below)
    if not lab.any():
        raise SystemExit(f"no piece of {a.min_sq_in} square inch or more on this page; nothing written")
    F = P + off[..., None].astype(np.float64) * normals(P, K, a.centre)
    ok = (lab > 0) & np.isfinite(F).all(-1)
    count, deep = np.bincount(lab.ravel()), area_3d(P, K, lab)
    a.out.mkdir(parents=True)
    s = np.s_[::a.step, ::a.step]
    for i, name in enumerate("xyz"):
        tifffile.imwrite(a.out / f"{name}.tif", np.where(ok, F[..., i], -1)[s].astype(np.float32), compression="zlib")
    tifffile.imwrite(a.out / "label.tif", np.where(ok, lab, 0)[s].astype(np.uint32), compression="zlib")
    tifffile.imwrite(a.out / "offset.tif", np.where(ok, off, np.nan)[s].astype(np.float32), compression="zlib")
    lo, hi = F[ok].min(0).tolist(), F[ok].max(0).tolist()
    (a.out / "meta.json").write_text(json.dumps({"format": "tifxyz", "type": "seg", "uuid": a.out.name, "scale": [1 / a.step, 1 / a.step], "bbox": [lo, hi]}, indent=2))
    sq, cm = inch ** 2, (inch * 2.54) ** 2
    with open(a.out / "pieces.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["piece", "sq_in_by_places", "sq_in_3d", "sq_cm_3d", "first_slice", "last_slice"])
        for k in range(1, len(count)):
            z = P[..., 2][lab == k]
            w.writerow([k, round(count[k] * sq, 4), round(deep[k] * sq, 4), round(deep[k] * cm, 4), round(float(z.min())), round(float(z.max()))])
    print(f"{len(count) - 1} pieces, {count[1:].sum() * sq:.3f} sq in by page places, {deep.sum() * sq:.3f} sq in ({deep.sum() * cm:.2f} sq cm) in 3D, "
          f"{100 * (lab > 0).sum() / K.sum():.1f}% of the page; step limit {limit:.2f} voxels; written to {a.out}")


if __name__ == "__main__":
    main()
