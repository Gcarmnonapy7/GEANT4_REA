#!/usr/bin/env bash
# Builds exampleB4a and raybox_micro against each installed Geant4 variant (default: all three).
set -euo pipefail
cd "$(dirname "$0")/../sim/geant4-b4"
export PATH=/usr/bin:/bin
(($#)) || set -- g4_o2_native g4_o3_lto g4_vecgeom
for v in "$@"; do
  cmake --preset "$v" >/dev/null
  cmake --build "../../build/sim/$v" -j 4 | tail -1
done
