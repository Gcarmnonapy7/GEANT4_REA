#!/usr/bin/env bash
# Builds and installs Geant4 for one variant. Flags come from sim/geant4-b4/CMakePresets.json.
# Usage: build_geant4.sh g4_o2_native|g4_o3_lto|g4_vecgeom      (JOBS=n, MEM_MAX=8G)
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD variant=${1:?variant required} jobs=${JOBS:-8}
export PATH=/usr/bin:/bin  # keep conda libraries and tools out of the build

# Re-exec under a memory cap, so that a runaway link kills the build and not the desktop.
if [[ -z ${G4_CAPPED:-} ]] && systemctl --user is-system-running >/dev/null 2>&1; then
  exec systemd-run --user --scope -q -p MemoryMax="${MEM_MAX:-8G}" -p MemorySwapMax=2G \
    env G4_CAPPED=1 JOBS="$jobs" nice -n 10 "$0" "$@"
fi

preset() { python3 - "$variant" "$1" <<'P'
import json, sys
p = {x["name"]: x for x in json.load(open("sim/geant4-b4/CMakePresets.json"))["configurePresets"]}
print({**p["base"]["cacheVariables"], **p[sys.argv[1]]["cacheVariables"]}[sys.argv[2]])
P
}
pinned() { # section, checkout
  local want; want=$(python3 -c 'import sys,tomllib; print(tomllib.load(open("versions.lock","rb"))[sys.argv[1]]["commit"])' "$1")
  [[ $(git -C "$2" rev-parse HEAD) == "$want" ]] || { echo "$2 is not at the pinned commit" >&2; exit 1; }
}
flags=$(preset CMAKE_CXX_FLAGS_RELEASE) usolids=$(preset GEANT4_USE_USOLIDS)
common=(-G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=/usr/bin/gcc -DCMAKE_CXX_COMPILER=/usr/bin/g++
  -DCMAKE_CXX_FLAGS_RELEASE="$flags" -DCMAKE_C_FLAGS_RELEASE="$flags"
  -DCMAKE_JOB_POOLS=link=1 -DCMAKE_JOB_POOL_LINK=link)

if [[ $usolids != OFF && ! -e build/install/vecgeom/.done ]]; then
  pinned vecgeom third_party/VecGeom
  cmake -S third_party/VecGeom -B build/vecgeom "${common[@]}" -DCMAKE_INSTALL_PREFIX="$root/build/install/vecgeom" \
    -DBUILD_TESTING=OFF -DVECGEOM_GDML=OFF
  cmake --build build/vecgeom -j "$jobs"
  cmake --install build/vecgeom >/dev/null
  touch build/install/vecgeom/.done
fi

pinned geant4 geant4-ref/geant4
args=(-DGEANT4_BUILD_MULTITHREADED=OFF -DGEANT4_USE_SYSTEM_EXPAT=OFF -DGEANT4_INSTALL_EXAMPLES=OFF
  -DGEANT4_INSTALL_DATA=ON -DGEANT4_INSTALL_DATADIR="$root/build/geant4-data" -DGEANT4_USE_USOLIDS="$usolids")
if [[ $flags == *-flto* ]]; then args+=(-DCMAKE_AR=/usr/bin/gcc-ar -DCMAKE_RANLIB=/usr/bin/gcc-ranlib); fi
mkdir -p build/geant4-data
cmake -S geant4-ref/geant4 -B "build/geant4/$variant" "${common[@]}" "${args[@]}" \
  -DCMAKE_PREFIX_PATH="$root/build/install/vecgeom" -DCMAKE_INSTALL_PREFIX="$root/build/install/$variant"
cmake --build "build/geant4/$variant" -j "$jobs"
cmake --install "build/geant4/$variant" >/dev/null
echo "$variant installed"
