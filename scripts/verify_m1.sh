#!/usr/bin/env bash
# M1 exit gate: Geant4 variants, oracle, sweeps and parity. Exits 0 only if every check passes.
set -uo pipefail
cd "$(dirname "$0")/.."
export PATH="$PWD/.venv/bin:$PATH"
fails=0
check() { # name, command...
  local name=$1 out; shift
  if out=$("$@" 2>&1); then echo "PASS  $name"; else echo "FAIL  $name"; fails=$((fails + 1)); fi
  [[ -z $out ]] || sed 's/^/        /' <<<"$out"
}
cached() { sed -n "s/^$2:[A-Z]*=//p" "build/geant4/$1/CMakeCache.txt"; }
variants() {
  local v want rc=0
  for v in g4_o2_native g4_o3_lto g4_vecgeom; do
    want=$(python3 -c 'import json,sys
p={x["name"]:x for x in json.load(open("sim/geant4-b4/CMakePresets.json"))["configurePresets"]}
c={**p["base"]["cacheVariables"],**p[sys.argv[1]]["cacheVariables"]}
print(c["CMAKE_CXX_FLAGS_RELEASE"]+"|"+c["GEANT4_USE_USOLIDS"])' $v)
    [[ "$(cached $v CMAKE_CXX_FLAGS_RELEASE)|$(cached $v GEANT4_USE_USOLIDS)" == "$want" ]] || { echo "$v: Geant4 was not built with $want"; rc=1; }
    [[ -x build/sim/$v/exampleB4a && -x build/sim/$v/raybox_micro ]] || { echo "$v: executables missing"; rc=1; continue; }
    ldd build/sim/$v/exampleB4a | grep -q "build/install/$v/lib/libG4geometry" || { echo "$v: linked to the wrong Geant4"; rc=1; }
    (cd build/sim/$v && sha256sum exampleB4a raybox_micro) | sed "s|\$| ($v)|"
    sha256sum "$(readlink -f build/install/$v/lib/libG4geometry.so)" | sed "s|/.*/|libs: |; s|\$| ($v)|"
  done
  # VecGeom must really replace G4Box, in that variant only. Geant4 renames its wrapper class to G4Box, so look
  # for the adapter around VecGeom's box, and for the native method.
  local syms adapter native
  for v in g4_o2_native g4_o3_lto g4_vecgeom; do
    syms=$(nm -DC "build/install/$v/lib/libG4geometry.so") || { rc=1; continue; }
    adapter=$(grep -c 'G4UAdapter<vecgeom::UnplacedBox' <<<"$syms"); native=$(grep -c ' T G4Box::DistanceToIn' <<<"$syms")
    if [[ $v == g4_vecgeom ]]; then ((adapter > 0 && native == 0)); else ((adapter == 0 && native == 2)); fi ||
      { echo "$v: wrong G4Box implementation (adapter $adapter, native $native)"; rc=1; }
  done
  return $rc
}
check "M0 repository checks"            ./scripts/verify_m0.sh --repo-only
check "three variants, pinned flags"    variants
check "ray set is reproducible"         bash -c 'sim/geant4-b4/raybox/make_rays.py | cmp - sim/geant4-b4/raybox/rays.csv'
check "thresholds are locked"           grep -q '"status": "locked"' pipeline/lakehouse/thresholds.json
check "oracle and distance parity"      python3 scripts/check_m1.py oracle
check "energy parity"                   python3 scripts/check_m1.py energy
check "timed sweeps"                    python3 scripts/check_m1.py sweeps
echo
if ((fails)); then echo "M1: $fails check(s) failed"; exit 1; fi
echo "M1: all checks passed"
