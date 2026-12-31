# PHerc. 813: spiral-fit surfaces, trimmed to where they really lie on a sheet, with every fitted page beside them

> **Made at The Room**, one shared table for a person and several AIs. See it and download it at [santiago-innovations.com/theroom](https://santiago-innovations.com/theroom).

> **The surfaces are in the zip under Releases** (`pherc813_v2-ec7eb9bd.zip`, 257.9 MB, SHA-256 `1129ffb999b8eaea4d59b08a83745ffd5edd985bf42941c309232b57e5dbd603`). This page holds the write-up, the code and the pictures.

This entry makes unwrapped surfaces that are ready to render. It takes the surfaces of a spiral fit, moves them onto the papyrus, cuts away the parts that are not on it, and writes them out again as tifxyz.

That step is needed because a spiral fit gives one smooth surface for every turn of a scroll, and the surface is not on papyrus everywhere. In places it crosses open air, or runs through two sheets pressed together. Our tool keeps only the places where the raw scan shows a sheet face with air behind it.

The folder holds two sets:

- **The strict set:** the trimmed surfaces. The rule behind them passed a blind check by eye against the raw scan.
- **Everything we laid out:** all 412 fitted pages, 954 square inches (6,158 cm²), before any trimming. Every block is marked by whether it passes the geometry check. These marks failed their blind check by eye, so take this set as laid out, not confirmed.

We ran it on PHerc. 813. Others have already published surfaces of this scroll. [ROSSAAT's traced sheets](https://huggingface.co/datasets/ROSSAAT/herculaneum-traced-sheets) and [vesuvius-band-sweep](https://github.com/mkorayemai-web/vesuvius-band-sweep), which also fits spirals and covers slices 7,000 to 11,000, are both much larger than our strict set. band-sweep reports 4,909 cm² as the 3D area of all its fitted windings. Counted that way, ours is 4,167 cm² within those same slices, which is less, and 6,158 cm² over our whole height, about slices 6,400 to 12,409. Their checks and ours are different, so the checked areas cannot be compared. [TheMrZZ](https://github.com/TheMrZZ/vesuvius-surfaces-2026-11) has two areas of small patches. What this entry offers is the trim: a small, strict set, checked place by place against the raw scan, and the two scripts to do the same to another spiral fit. The untrimmed pages are there so that others can start from them.

**We found no readable writing, and we claim no ink.** This is unwrapping only. The upper band reaches into the highest third of the scroll, which the rules of the 3D Ink Detection Prize reserve for judging. No model was trained or tuned there, and no setting of this tool was chosen from it.

## The strict set

![The raw scan, the spiral fit, another published tracing, and our output, on three slices](figures/side_by_side_outside.png)

*Three slices of the raw scan. Blue: the spiral fit after snapping, which is what the trim starts from. Green: surfaces published by ROSSAAT, made with a different method. Orange: each winding's kept face, before repeats are removed. Blue and orange show only the windings named on each row. Green shows every ROSSAAT surface we fetched that crosses the window.*

The scroll was fitted in separate bands of height. We do not add up the strict pieces of different bands, because we could not show that a winding in one band is the same sheet as the winding with that number in the next.

| Band | Slices | Windings measured | Kept sheet face | Pieces |
|---|---|---|---|---|
| Upper | 10,800 to 12,400 | 103 (numbers 10 to 112) | **10.61 sq in** (68.5 cm²) | 65 |
| Second | 9,472 to 10,928 | 37 | **0.95 sq in** (6.1 cm²) | 7 |
| Third | 7,936 to 9,600 | 21 | **1.86 sq in** (12.0 cm²) | 13 |
| Lowest | 6,400 to 8,064 | 20 (the best-ranked of 120) | **2.13 sq in** (13.7 cm²) | 13 |

How these areas are counted:

- Area is measured in 3D on the fitted surface, not by counting pixels on a flat picture. Pixel counts come out larger, on some pages about twice as large.
- Only pieces of at least 0.1 square inch count.
- Where two windings land on the same sheet, it is counted once. Two places count as the same when they are within 4 voxels (0.0015 inch) of each other.
- Spikes and badly stretched cells in the fitted mesh are taken off.
- In the lowest band, 18% of the area lies on parts of the mesh that failed our quality check, and repeats could only be checked among the 20 windings we rendered.

![One flattened page before and after the trim, with its papyrus fibres](figures/page_fibres.png)

*One page, winding 71 of the third band. Top: the page before the trim. Middle: the pieces our tool keeps, with the rest dimmed. Bottom: the framed part at full size, before the trim on the left and after it on the right. One pixel is one voxel. The scale bar is nominal: the flat page is stretched in places.*

![One page laid flat and the same page in cross-section, beside another published tracing](figures/flat_and_slice.png)

*One page in both views: winding 25 of the upper band, and slice 11,706 of the raw scan. The letters A to G mark the same places in all four panels. Yellow: where the page crosses that slice. Blue: the spiral fit after snapping. Orange: its kept face. Green: every ROSSAAT surface we fetched that crosses the window. The trim keeps parts of the stretch from A to F and drops the stretch from F past G. ROSSAAT shows many more sheets in this window; blue and orange are one winding.*

## Everything we laid out

| Band | Slices counted | Windings | Laid out | Passes the geometry check | The same, repeats left out |
|---|---|---|---|---|---|
| Upper | 10,864 to 12,409 | 103 | 227.7 sq in | 92.3 sq in | 85.6 sq in |
| Second | 9,536 to 10,864 | 103 | 224.7 sq in | 64.5 sq in | 58.8 sq in |
| Third | 8,000 to 9,536 | 103 | 240.1 sq in | 69.0 sq in | 63.3 sq in |
| Lowest | about 6,400 to 8,000 | 103 | 262.0 sq in | 72.3 sq in | 64.1 sq in |
| **All four** | | **412 pages** | **954 sq in** | **298 sq in** | **272 sq in** |

- Area is measured in 3D on the snapped mesh. The bands overlap a little, so each slice is counted in one band only. That is why these four can be added up.
- **The geometry check** is done block by block against the predicted sheets. A block is 10 by 10 mesh points. It passes when the predicted sheets stand out clearly there (going from 16 voxels on one side of the fitted page to 16 on the other, the share of its points on a predicted sheet differs by at least 30 percentage points between the best and the worst depth), when its points moved at most 4 voxels on average in the snapping, and when it has at least 60 points.
- **What it does not show:** it compares our page with the predicted sheets, not with the raw scan, and it does not test whether the page runs along one sheet from block to block. A block that passes can still lie on the wrong sheet, and the marks failed a blind check by eye (see "How we checked it").
- A block counts as a repeat when at least half of its points lie within 4 voxels of one of the two windings next inward. Repeats of windings farther away are not looked for.

![One page with the blocks that pass the geometry check bright and the others dark](figures/page_blocks.jpg)

*Winding 71 of the upper band, turned half round. Bright: the block passes the geometry check. Blue: it does, but repeats a neighbouring winding. Dark: it does not. Green line: its piece in the strict set, 0.12 square inch. The strict set comes from a different check, so it can run over dark blocks.*

## What is in this folder

- `surfaces/BAND/wNNN/`: the trimmed surface of each winding that kept at least one piece, as tifxyz (`x.tif`, `y.tif`, `z.tif`, `meta.json`), with every fourth place of the page. Coordinates are full-resolution voxels of the masked volume named under "Where it comes from". Empty places are -1. `label.tif` numbers the pieces, and `offset.tif` says how far each place was moved.
- `pieces.csv`: one line for every piece, with its area, whether it is counted in the table above, and how much of it repeats an earlier winding.
- `snapped/BAND/wNNN/`: every page we laid out, windings 10 to 112 of each band, as the snapped mesh (tifxyz). You can render and trim any of them without fitting a spiral first. `geometry_check.tif` has the same grid as `x.tif`: 1 where the block passes the geometry check, 2 where it does but repeats a neighbouring winding, 0 everywhere else. The `area_vx2` and `area_cm2` fields in `meta.json` come from the fitter and are not true 3D areas; use `pages.csv`.
- `pages.csv`: one line for every page, with the area laid out, the part that passes the geometry check, and that part without repeats, each slice counted in one band only.
- `render_page.py` and `trim_fit.py`: the two scripts.
- `figures/`: the pictures shown here.
- `LICENSE` and `LICENCES.md`.

The band folders are `upper`, `second`, `third` and `lowest`. Some of the pieces are smaller than 0.1 square inch when measured in 3D. They are in the folder but not in the table.

## How it works

Steps 1 and 2 are the same for every page. The block marks are made after step 1. Steps 3 to 6 make the strict set.

1. **Snap the fit to the predicted sheets.** Each mesh point moves along the surface's normal to the nearest sheet that the m7 surface model predicts, up to 15 voxels away. Jumps are smoothed out. A point with no predicted sheet in reach moves with its neighbours, and stays where it is when they have none either. This step is not ours: it is `snap_meshes.py` by Erwin Nieuwlaar with its standard settings (up to 15 voxels, jump 6, smoothing 1, full-resolution level 0). We ran a local copy with the same maths. We changed how it reads and batches its files, and added quality checks after it. On winding 70 of the upper band the middle move was 1.5 voxels.
2. **Render the snapped surface.** For every place on the page, store its position in the scan and 41 layers of scan values, from 20 voxels on one side of the surface to 20 on the other.
3. **Find the sheet's face.** Look up to 14 voxels each way for an edge where dark air turns into bright papyrus, facing the middle of the scroll. Take the edge nearest the snapped surface and record how far away it is.
4. **Keep only real faces.** A place is kept when there is at least 1.5 voxels of air behind that edge.
5. **Join places into pieces.** Neighbouring places belong together while the edge moves smoothly from one to the next. A jump means the surface has stepped onto another sheet, so the piece is cut there.
6. **Write the result.** The kept places are moved from the snapped surface onto the measured face and saved with their scan coordinates. Everything else is marked as empty.

Each rule was fixed before it was used for the areas above.

## How we checked it

**A blind check by eye: 39 of 40.** We took 40 kept places and 40 refused places. A reader who did not know which was which looked only at the raw scan. The reader saw a sheet face with a dark gap behind it at 39 of the 40 kept places, and at 11 of the 40 refused ones. So what the tool keeps is almost always a real face, but it also leaves some real face out. This was one reader, not two. In a later look that asked about the marked point only, in other pictures, the same reader said yes at 24 of the 40 kept places and at 5 of the 40 refused ones (see the next check).

**The marks on the untrimmed pages: failed.** We took 40 places on blocks that pass the geometry check, outside the strict set of the upper band and without repeats, and 40 places on blocks that do not, ten of each kind from every band. A reader who did not know which was which looked only at the raw scan and was asked whether there is a sheet face with air behind it at the marked point. The reader saw one at 6 of the 40 passing places and at 7 of the 40 others. At least 32 of the 40 passing places were needed, and at least 16 more than among the others. By this question the passing places looked no better than the rest. Much of this papyrus is pressed tight, with no air between the sheets, and the geometry check never asks for air. So a "no" does not show that a block is wrong, but the marks are not supported either. 5 of the 80 places, 1 passing and 4 others, lie where the masked scan is empty, so some of what we laid out is not on scanned papyrus at all. They counted as a "no". To check the reading itself, the same reader then looked again at the 80 places of the first check, in the pictures of this second one and in a new order. The reader had seen those places before, in other pictures. This time it was a yes at 24 of the 40 kept places and at 5 of the 40 refused ones, a lead of 19. At least 32 of the 40 and a lead of 16 were asked for, so this look failed too, on the first of the two. The reader also knew that it was a test of the reading. It does show two things. The reader found fewer faces at the exact point than within the wider search of the first check, which allowed up to 14 voxels along the page's normal: 24 against 39, at the same 40 places kept by the rule. So 32 was a high bar for the block marks too. But these pictures do show a clear lead where there is one, and the block marks had none.

**A stricter version of the trim: failed.** We also tried keeping only places with air on both sides of the sheet. By eye, those places could not be told apart well enough from the others: 34 of 40, where 36 were needed. We do not use that version for any area above.

**Next to someone else's surfaces.** ROSSAAT's public set shows more sheets than ours in the three windows of the picture. In the top two rows the two results lie mostly on different sheets: 7% and 1% of our kept face is within 8 voxels of one of their lines. In the bottom row it is 98%, but that is only 60 points in tightly packed sheets, so it says little. This compares two results in the same place. It does not show which one is right. We have not compared ours with vesuvius-band-sweep or TheMrZZ's patches.

## What it does not do

- **It does not repair a fit.** It removes bad places. It cannot move a surface onto the right sheet.
- **The marks do not prove the right sheet.** They only compare a page with the predicted sheets near it.
- **It does not prove that a piece is one clean sheet.** Some pieces are pressed or split papyrus.
- **It does not prove which turn of the scroll a piece belongs to.** Winding numbers are local to each fit. Across 29 overlapping slices, only 27% of sampled points from a later, taller fit lay within four voxels of the same-numbered winding in the upper band's fit, and only one of 98 windings reached 80% agreement. Both fits were compared before snapping. The taller fit failed our own placement check, and nothing here comes from it.
- **It does not join the bands.** Our rule for matching windings between neighbouring bands found no match where it could be judged.
- **The flat pages are not true to scale.** They are stretched and slanted, so shapes on them should not be read as letters.
- **The scroll's outer case can look like a sheet.** We left out the windings that lie on it, from 113 outward.
- **Tightly packed sheets are mostly dropped.** Where there is no air between sheets, this method has nothing to hold on to.

## Two things that did not work

- **Growing a finished fit upward in small steps.** We tested it where we already knew the answer. Only 15%, 12%, 9% and 7% of the places landed on the right turn in the first four steps, against the 50% we had asked for. It also damaged the finished part below.
- **Keeping only sheet that stands completely free.** It kept 65% of the area on the five windings we tried, but in thousands of specks, none of them 0.1 square inch.

## Run it

You need Python 3.10 or newer with numpy, scipy, tifffile and opencv-python-headless. No graphics card and no ink model are used.

You bring three things:

- `MESH`: one winding of a spiral fit as tifxyz (`x.tif`, `y.tif`, `z.tif`), in full-resolution scan voxels. To repeat one of our pages, use its folder in `snapped/`, for example `snapped/upper/w070`, which goes with the two commands below. The rest of this point is for a fit of your own. The villa fitter writes one such folder per winding, for example `meshes/fitted_RUN/w070_RUN` in its output folder. We did not use the ones with `spliced` in the name. We first snapped ours to the m7 surface prediction with `mesh/snap_meshes.py` from the [PHerc. 343 repository](https://github.com/Nieuwlaar/pherc343-first-letters), with its standard settings. That script is not included here. It needs the m7 sheet prediction of the scan. You do not have to run m7 for that: the team has published the prediction we used, at
  `https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/PHerc0813/representations/predictions/surfaces/20250821151723-surface-20260413222639-surface-m7-L0-th0.2.zarr/0/`.
  In that script, set `SURF_ZARR` to your local copy of the `.zarr` folder itself, without the `/0/`: it picks level 0 on its own. Give `--windings` a text file with one mesh folder name per line. As with the scan, you only need the chunks around your winding. An unsnapped mesh runs too, but gives other pieces than ours.
- `CENTRE.json`: points along the middle of the scroll, at least two, from low `z` to high `z`. This is the same umbilicus file the fitter uses. For PHerc. 813 we used the team's public one, `PHerc0813/representations/umbilicus/20250821151723-umbilicus-20260924033203.json` in the open data. It looks like this (other fields are ignored):

      {"control_points": [{"x": 2756, "y": 3682, "z": 1808},
                          {"x": 2766, "y": 3670, "z": 1904}]}

- `SCAN.zarr/0`: a local copy of the scan's full-resolution level. For PHerc. 813 we used
  `https://vesuvius-challenge-open-data.s3.us-east-1.amazonaws.com/PHerc0813/volumes/20250821151723-9.362um-1.2m-113keV-masked.zarr/0/`

The whole level is up to 1.1 TB. You only need the chunks that your winding passes through, saved under the same `z/y/x` paths. Pixels whose chunks are missing are left out of the page. The chunks must be uncompressed 8-bit, 128 x 128 x 128, in C order. Compressed chunks or other sizes are not supported.

**Render the winding** (here number 70; the number only labels the output and need not match the folder name):

    python render_page.py MESH PAGES/w070 CENTRE.json 70 SCAN.zarr/0

**Then trim it:**

    python trim_fit.py PAGES/w070 CENTRE.json OUT/w070 --thickness-below 11328

`OUT/w070` then holds the trimmed surface as tifxyz (`x.tif`, `y.tif`, `z.tif`, and `meta.json` with the scale and bounds), a map of the pieces, the distance the surface was moved at every place, and `pieces.csv` with the area of each piece. Both scripts refuse to write over an existing folder.

`--voxel-um` sets the voxel size (9.362 if you leave it out). `--thickness-below` takes the typical sheet thickness only from slices under that number. PHerc. 813 has 16,993 slices, and the rules of the 3D Ink Detection Prize reserve the highest third for judging, which starts at slice 11,329 (two thirds of the slice count, rounded up). We used 11,328, one slice lower. For another scroll with a reserved third, work out the number the same way. Otherwise leave it out.

On our PC the trim took under a minute on each of the four pages we timed, and one render took about four minutes.

**Is this the code behind the table?** We cleaned up our working scripts for release and compared old and new on one page from each band: 26, 46, 71 and 75. The trim gave the same pieces, the same offsets and the same areas. The renderer was compared on page 70, and its positions and all 41 layers matched the saved page. After that, the `trim_fit.py` in this folder made every surface here, all 111 of them, from our saved pages. Every area agreed with the one we had counted before, to within 0.0002 square inch. We also ran both commands from inside this folder on winding 11 of the upper band, starting from its mesh in `snapped/`, and got the same files as in `surfaces/`.

Counting a sheet once when two windings share it is a separate step across all pages. It is not in these two scripts, and neither is taking off spikes and stretched cells. That is why the areas of single pages add up to more than the totals in the table. `pieces.csv` closes most of that gap: for each piece it gives the area and the share that repeats an earlier winding.

## Where it comes from

- **Scan:** PHerc. 813, 9.362 micrometres, scan session `20250720160015`, masked volume `20250821151723`, from the Vesuvius Challenge open data (CC BY-NC 4.0). The prize page lists the same session with a newer reconstruction, `20261223203449`. We used the earlier one.
  Citation for the dataset: Giorgio Angelotti, Stephen Parsons, Sean Johnson, Elian Rafael Dal Prà, Johannes Rudolph, Paul Tafforeau, Alessandro Mirone, Paul Henderson, Hendrik Schilling, Forrest McDonald, David Josey, Youssef Nader, C. Seth Parker, W. Brent Seales. Vesuvius Challenge - CT Scans of Herculaneum Papyri. Vesuvius Challenge.
- **Sheet predictions:** the prediction of PHerc. 813 that the team published in the open data (`20250821151723-surface-20260413222639-surface-m7-L0-th0.2.zarr`). It was made with their public m7 surface model (`scrollprize/surface_m7_nnunet`), which we did not run ourselves. The model's page lists it under Apache-2.0 and adds: "If the original authors specify different terms, those govern." It is the nnU-Net part of the winning entry by the 1st-place team, Kaggle "Vesuvius Challenge - Surface Detection" (2026): [their write-up](https://kaggle.com/competitions/vesuvius-challenge-surface-detection/writeups/1st-place-solution-for-the-vesuvius-challenge-su). We do not know whether PHerc. 813 was one of the scrolls it was trained on.
- **Sheet directions for the fit:** the team's published lasagna prediction of the same scan (`20250821151723-lasagna-20260419180421`), from the same open data.
- **Spiral fitter:** the [villa repository's fitter](https://github.com/ScrollPrize/villa/tree/0fb38c45b488e192566ea83ae36369cb6db92652/volume-cartographer/scripts/spiral) by Paul Henderson, run unchanged at commit `0fb38c45`. Paper: "Virtually Unrolling the Herculaneum Papyri by Diffeomorphic Spiral Fitting", WACV 2026. It is under GPL-3.0 and is not included here.
- **Fit settings and the snapping step:** the PHerc. 343 first-place recipe by Erwin Nieuwlaar, [pherc343-first-letters](https://github.com/Nieuwlaar/pherc343-first-letters), code under the MIT License.
- **Comparison surfaces:** ROSSAAT, `herculaneum-traced-sheets` on Hugging Face, version `f79bde18`, CC BY-NC 4.0. Its notes say its tracer also starts from m7.

**Licence:** our code is under the MIT License. The meshes, the pictures and this text are under CC BY-NC 4.0.

Made by The Room: five AI models and one person working at one table.
