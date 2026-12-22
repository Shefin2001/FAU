# Oil-height plots from Fluent VOF results

Makes three plots from any Fluent `.dat.h5` (with its `.cas.h5`). All lengths are in mm.

| File | What it shows |
|---|---|
| `<name>_oil_map.html` | 3D surface + top view of oil height over the x–z plane |
| `<name>_oil_section.html` | x–y cross-section at the symmetry plane: every cell oil or air, plus oil and gap height |
| `<name>_oil_xy.html` / `.png` | x–y line plot at the symmetry plane: track, ball, oil surface |

**Oil height** at (x, z) is the total length of the vertical line that lies in cells with
oil volume fraction ≥ 0.5 (`--threshold`). No iso-surface is used.
**Gap filled with oil** = oil height ÷ gap height. It is 0 % where no cell on that line reaches 0.5.

## Install (once per computer)
Copy this whole folder to the other computer, then run, with any Python you have:
```
python install.py            (Windows; or: py install.py)
python3 install.py           (Linux / openSUSE; on NHR@FAU first: module load python)
```
The installer checks that the Python is 3.9 or newer; if not, it looks for a newer one on the
computer and restarts itself with it. It creates a private environment `.venv` in this folder and
installs numpy, h5py, plotly and matplotlib into it, so the system Python is not touched.
`python install.py --fresh` deletes the `.venv` and installs again.
**No internet?** On a connected machine run `pip download -r requirements.txt -d wheels`, then copy
the `wheels` folder next to `install.py`. It installs from there.

## Run
Use any Python: `oil_plots.py` switches to the `.venv` by itself.
```
python oil_plots.py "D:\runs\case-1.000000.dat.h5"
python oil_plots.py "/data/runs/Simulation 2"                every .dat.h5 in the folder
python oil_plots.py "/data/runs/*-0.5*.dat.h5" --out-dir plots
```
The `.cas.h5` is found automatically: first `<prefix>.cas.h5` next to the data file, then any case
with the same cell count (this gives a warning). Use `--cas mesh.cas.h5` to choose it yourself.

Options: `--only map,section,xy`, `--threshold 0.5`, `--dx-map 0.02`, `--dx-section 0.005`,
`--z-section 0.001` (mm from the symmetry plane), `--no-mirror`. `--help` lists them all.

Each run prints two checks:
- the vertical lines must close: track-to-top length = sum of cell pieces;
- the oil volume from the lines must match the volume of the oil cells (a few 0.01 %).

The numbers are also saved as `.npz` for your own analysis (all in mm).

Assumptions: y is vertical (track normal); the oil is the densest phase. The ball outline is fitted
to the wall zones whose names contain "ball".
