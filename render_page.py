"""Render one fitted winding for trim_fit.py on CPU.

Use Python 3.10+ with numpy, scipy, tifffile and opencv-python-headless.
Run once per winding, for example
    python render_page.py MESH PAGES/w070 UMBILICUS.json 70 SCAN.zarr/0

MESH holds x.tif, y.tif and z.tif in full-resolution scan voxels.
Use the matching centerline JSON with control_points ordered by increasing z.
Supply one or more local level-0 roots in priority order, each containing
z/y/x chunks of 128 cubed uncompressed uint8 samples in C order.
Our example uses PHerc 813 volume 20250821151723 (9.362 microns).
Missing chunks invalidate affected samples.
Use a new output directory. Allow several GB of RAM per full page.
The grid approximates arc length and can distort area. No ink model runs.
"""
import argparse
import json
import time
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
import tifffile
from scipy.ndimage import gaussian_filter as G, map_coordinates as MC

cv2.setNumThreads(1)

def coverage_masks(kept, layers):
    """Use saved byte values. K_reader is a subset of the page and face mask K."""
    assert layers.shape == (41, *kept.shape) and layers.dtype == np.uint8
    page = kept & layers.any(axis=0)
    reader = page & layers[12:29].any(axis=0)
    return (page, reader)

def render(D, out, centre, roots, winding, check=False):
    if out.exists() and not check:
        raise FileExistsError(out)
    W = [winding]
    con = json.loads(centre.read_text(encoding='utf-8-sig'))['control_points']
    if len(con) < 2 or any((a['z'] >= b['z'] for a, b in zip(con, con[1:]))):
        raise ValueError('Expected increasing control-point z')
    Z = [c['z'] for c in con]
    t0 = time.time()
    M = np.stack([tifffile.imread(D / (k + '.tif')).astype('f8') for k in 'xyz'], -1)
    M[~((M[..., 0] > 0) & (M[..., 2] > 0))] = np.nan
    own = np.full(M.shape[1], winding)
    ok = np.isfinite(M[..., 0])
    rows = np.flatnonzero(ok.mean(1) > 0.5)
    if len(rows) < 2:
        raise ValueError('Need two rows with majority valid coordinates')
    M = M[rows[0]:rows[-1] + 1]
    ok = np.isfinite(M[..., 0])
    # Estimate the spacing of each grid interval from valid mesh edges.
    sc = np.nanmedian(np.linalg.norm(np.diff(M, axis=1), axis=-1), 0)
    sc = np.where(np.isfinite(sc), sc, 20)
    arc = np.r_[0, np.cumsum(sc)]
    sr = np.nanmedian(np.linalg.norm(np.diff(M, axis=0), axis=-1), 1)
    ver = np.r_[0, np.cumsum(np.where(np.isfinite(sr), sr, 20))]
    H, Wd = (int(ver[-1]), int(arc[-1]))
    print('turns', W, '| mesh', M.shape, '| picture', H, 'x', Wd, 'px')
    ci = np.interp(np.arange(Wd), arc, np.arange(len(arc))).astype('f4')
    ri = np.interp(np.arange(H), ver, np.arange(len(ver))).astype('f4')
    mx, my = np.meshgrid(ci, ri)
    F = np.where(ok[..., None], M, 0).astype('f4')
    P = cv2.remap(F, mx, my, cv2.INTER_LINEAR)
    K = cv2.remap(ok.astype('f4'), mx, my, cv2.INTER_LINEAR) > 0.999
    # Smooth before computing normals and orient the mesh outward as a whole.
    Q = np.stack([G(P[..., k], 3) for k in range(3)], -1)
    a, b = (np.gradient(Q, axis=0), np.gradient(Q, axis=1))
    N = np.cross(a, b)
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-09
    cx, cy = (np.interp(P[..., 2], Z, [c['x'] for c in con]), np.interp(P[..., 2], Z, [c['y'] for c in con]))
    s = np.sign(np.nanmedian(((P[..., 0] - cx) * N[..., 0] + (P[..., 1] - cy) * N[..., 1])[K]))
    N *= s
    print('outward share of normals %.1f%%' % (100 * (((P[..., 0] - cx) * N[..., 0] + (P[..., 1] - cy) * N[..., 1])[K] > 0).mean()))
    if not np.isfinite(s) or s == 0:
        raise ValueError('Cannot orient normals')

    @lru_cache(maxsize=512)
    def chunk(z, y, x):
        key = f'{z}/{y}/{x}'
        path = next((root / key for root in roots if (root / key).is_file()), None)
        if path is None:
            return None
        return np.fromfile(path, dtype='u1').reshape(128, 128, 128)

    def readbox(lo, hi):
        from itertools import product
        B = np.full(tuple(hi - lo), np.nan, dtype='f4')
        for index in product(*(range(a // 128, (b - 1) // 128 + 1) for a, b in zip(lo, hi))):
            origin = np.array(index) * 128
            a = np.maximum(origin, lo)
            b = np.minimum(origin + 128, hi)

            def section(o):
                return tuple(map(slice, a - o, b - o))
            block = chunk(*index)
            if block is not None:
                B[section(lo)] = block[section(origin)]
        return B
    # Sample all 41 depths. Drop a pixel if any depth lacks CT support.
    initial = int(K.sum())
    L = np.zeros((41, H, Wd), 'u1')
    d = np.arange(-20, 21)

    def tile(u):
        r, c = u
        sl = (slice(r, r + 256), slice(c, c + 256))
        k = K[sl]
        if not k.any():
            return
        p, n = (P[sl][k], N[sl][k])
        lo = np.floor(p.min(0) - 23).astype(int).clip(0)
        hi = np.ceil(p.max(0) + 24).astype(int)
        B = readbox(lo[::-1], hi[::-1])
        valid = np.ones(len(p), bool)
        for i, e in enumerate(d):
            q = p + e * n - lo
            values = MC(B, [q[:, 2], q[:, 1], q[:, 0]], order=1, mode='constant', cval=np.nan, output='f4')
            good = np.isfinite(values)
            valid &= good
            values[~good] = 0
            L[i][sl][k] = np.rint(values).astype('u1')
        if not valid.all():
            j, h = np.where(k)
            k[j[~valid], h[~valid]] = False
            L[:, r + j[~valid], c + h[~valid]] = 0
    print('samples with incomplete CT will be excluded')
    for r in range(0, H, 256):
        for c in range(0, Wd, 256):
            tile((r, c))
        print("Rows completed", min(r+256,H), "of", H, chunk.cache_info(), flush=True)
    print('excluded', initial - int(K.sum()), 'of', initial, flush=True)
    complete = int(K.sum())
    K, K_reader = coverage_masks(K, L)
    print('all 41 blank excluded from page', complete - int(K.sum()), 'additional 12-28 blank excluded from reader', int(K.sum()) - int(K_reader.sum()), 'reader retained', int(K_reader.sum()), flush=True)
    if not K.any() or not np.ptp(L[20][K]):
        raise ValueError('No usable CT coverage, check scan roots and mesh coordinates')
    print('CT range', L[20][K].min(), L[20][K].max(), 'valid', K.sum())
    geometry = dict(ci=ci, ri=ri + rows[0], P=P.astype('f4'), K=K,
                    K_reader=K_reader, turn=own[np.clip(np.rint(ci).astype(int), 0, len(own)-1)])
    if check:
        with np.load(out / 'geo.npz') as saved:
            for name, field in geometry.items():
                if name == 'K_reader' and name not in saved:
                    print('Older reference has no K_reader')
                    continue
                if not np.array_equal(field, saved[name]):
                    raise ValueError('Geometry differs: ' + name)
        for i, layer in enumerate(L):
            if not np.array_equal(layer, tifffile.imread(out / 'layers' / f'{i:02d}.tif')):
                raise ValueError(f'Layer {i} differs')
        print('Page geometry and all 41 layers match the saved page')
    else:
        (out / 'layers').mkdir(parents=True)
        for i, layer in enumerate(L):
            tifffile.imwrite(out / 'layers' / f'{i:02d}.tif', layer)
        np.savez(out / 'geo.npz', **geometry)
    print('layer means', [int(L[i][K].mean()) for i in (0, 10, 17, 20, 23, 30, 40)], f'{time.time() - t0:.0f} s')

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mesh", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("centre", type=Path)
    parser.add_argument("winding", type=int)
    parser.add_argument("roots", type=Path, nargs="+")
    parser.add_argument('--check', action='store_true', help='Compare against an existing output without writing')
    args = parser.parse_args()
    render(args.mesh, args.out, args.centre, args.roots, args.winding, args.check)
