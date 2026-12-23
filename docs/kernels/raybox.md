# Kernel: ray-box `DistanceToIn`

Returns the distance along direction `v` from point `p` to an axis-aligned box centred on the origin, or "no hit".

| Piece | Location |
| :--- | :--- |
| Geant4 code | `G4Box::DistanceToIn(p, v)` in `source/geometry/solids/CSG/src/G4Box.cc` |
| VecGeom path | `G4UAdapter<UnplacedVolume_t>::DistanceToIn` in `source/geometry/management/include/G4UAdapter.icc` |
| Ray set and generator | `sim/geant4-b4/raybox/rays.csv`, `make_rays.py` |
| Reference answers | `sim/geant4-b4/raybox/oracle.csv`, from `g4_o2_native` |
| Harness | `sim/geant4-b4/raybox/raybox_micro.cc` |
| Rattle contracts and proofs | `kernels/rattle-geom/` (M2) |

## Behaviour to reproduce

The box has half-lengths 50, 50 and 75 mm, the `Example B4` calorimeter. `delta` is half of Geant4's surface tolerance (1e-9 mm by default), so 5e-10 mm.

1. If the point is on or beyond a face (within `delta`) and is not moving towards the box along that axis, the answer is no hit.
2. Each axis gives an entry and an exit distance. A zero direction component uses `DBL_MAX` in place of its reciprocal.
3. `tmin` is the largest entry distance and `tmax` the smallest exit distance.
4. If `tmax <= tmin + delta`, the ray misses or only touches, so the answer is no hit.
5. If `tmin < delta`, the answer is 0. Otherwise it is `tmin`.

Geant4 defines this function for points outside or on the surface. Starts inside the box return 0. They are in the ray set to pin that behaviour down, not because the navigator relies on it.

## Ray set

4,096 rays: 2,560 general outside starts, 512 axis-parallel (some with negative zeros), 512 inside and 512 exactly on a face. The generator uses only integer and basic IEEE operations, so it gives the same bytes on every host.

## What the micro benchmark measures

- One virtual call through `G4VSolid`, as in Geant4's navigator, on data that fits in the L2 cache.
- The same rays repeat thousands of times, so the branch predictor learns them. This is a best case for branchy code. Real tracking would mispredict more often.
- Each result is the difference between a long and a short run, which cancels startup and file reading.
