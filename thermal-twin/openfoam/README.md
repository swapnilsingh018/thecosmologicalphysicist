# OpenFOAM 3D Multi-Region Conjugate Heat Transfer Reference Case

This directory contains the reproducible OpenFOAM (`chtMultiRegionSimpleFoam`) 3D unit-cell reference configuration corresponding to the split-flow microchannel cold plate (`Lx/2 = 35 mm` channel half-length, `0.32 mm` pitch, `1.2 mm` copper base, `1.6 mm` channel depth, water + copper regions).

## Regions
- `solid` — Copper cold-plate spreader + microchannel fin (`k = 398 W/(m·K)`), non-uniform heat-flux boundary on the bottom die footprint (`patch bottomDie`).
- `fluid` — Water coolant (`k = 0.62 W/(m·K)`, `cp = 4180 J/(kg·K)`), laminar/developing Poiseuille inlet at `x = 0` (central manifold spine) and fixed zero-gauge pressure outlet at `x = 35 mm`.

## Running (requires OpenFOAM v2312+ or Foundation v11+ / Docker)
```sh
./Allrun
```
Use this case to verify the reduced 2.5D FVM solver (`../solver/cht_solver.cpp`) against full 3D conjugate finite-volume solutions or to generate higher-dimensional training batches on a Linux/HPC node.
