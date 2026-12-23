#!/usr/bin/env bash
# M0 exit gate. Runs every check, then exits 0 only if all passed.
# --repo-only checks the files alone; it is NOT an M0 pass.
set -uo pipefail
cd "$(dirname "$0")/.."
export PATH="$PWD/.venv/bin:$PATH"
fails=0
check() { # name, fix, command...
  local name=$1 fix=$2 out; shift 2
  if out=$("$@" 2>&1); then echo "PASS  $name"
  else echo "FAIL  $name"; [[ -n $out ]] && tail -n 5 <<<"$out" | sed 's/^/        /'; echo "      fix: $fix"; fails=$((fails + 1)); fi
}
lock() { python3 -c 'import sys,tomllib; print(tomllib.load(open("versions.lock","rb"))[sys.argv[1]][sys.argv[2]])' "$1" "$2"; }

layout() {
  local p rc=0
  for p in CLAUDE.md README.md LICENSE versions.lock Makefile .gitignore .graphifyignore .graphifyrc \
    docs/{MILESTONES,MILESTONE_LOG}.md docs/kernels sim/geant4-b4 kernels/rattle-geom/{src,specs,proofs,lemmas} \
    pipeline/{runner,lakehouse,dashboards} pipeline/lakehouse/thresholds.json sample_lakehouse graphify-out \
    scripts/verify_m{0,1,2,3,4}.sh; do [[ -e $p ]] || { echo "missing $p"; rc=1; }; done
  return $rc
}
exclusions() { local p; for p in 'build/' 'bazel-*/' 'lakehouse/' 'third_party/' 'geant4-ref/'; do grep -qxF -- "$p" .graphifyignore || { echo "missing $p"; return 1; }; done; }
gcc_pin() { local v; v=$(g++ -dumpfullversion); echo "found $v"; [[ $v == "$(lock gcc version)" ]]; }
node_ok() { node -e 'console.log("found "+process.version);const[a,b,c]=process.versions.node.split(".").map(Number);process.exit((a==22&&(b>23||b==23&&c>=4))||(a==24&&(b>22||b==22&&c>=1))?0:1)'; }
py_pin() { local v; v=$(python3 -c 'import sys,importlib.metadata as m; print(m.version(sys.argv[1]))' "$1") || { echo "$1 not installed"; return 1; }; echo "found $v"; [[ $v == "$(lock "$2" version)" ]]; }
pmu() { # a real counter read on a P-core (or on CPU 0 of a non-hybrid host)
  local pre="" suf="" out
  [[ -d /sys/devices/cpu_core ]] && pre=cpu_core/ suf=/
  out=$(taskset -c 0 perf stat -j -e "${pre}cycles${suf},${pre}instructions${suf},${pre}branch-misses${suf},${pre}L1-dcache-load-misses${suf},${pre}LLC-load-misses${suf}" -- true 2>&1) || { echo "$out"; return 1; }
  [[ $(grep -c '"counter-value"' <<<"$out") -eq 5 ]] || { echo "$out"; return 1; }
  ! grep -E 'not (supported|counted)' <<<"$out"
}
graph() { # checks every graphify-out file git would commit
  local f; for f in graph.json GRAPH_REPORT.md graph.html; do [[ -s graphify-out/$f ]] || { echo "no $f"; return 1; }; done
  ! git ls-files -z -co --exclude-standard graphify-out | xargs -0 grep -lE '/home/|/Users/'
}
committed() { git rev-parse --verify -q HEAD && [[ -z $(git status --porcelain -- . ':!docs/MILESTONE_LOG.md') ]]; }

check "repository layout"            "restore the listed paths" layout
check "Graphify exclusions"          "restore .graphifyignore" exclusions
check "lock file and JSON schemas"   "make venv, then fix the listed errors" python3 scripts/check_repo.py
if [[ ${1:-} != --repo-only ]]; then
  check "g++ matches versions.lock"  "install the pinned GCC, or re-pin before any run" gcc_pin
  check "cmake, gdb, taskset, perf"  "install the missing package" bash -c 'for t in cmake gdb taskset perf; do command -v $t >/dev/null || { echo "missing $t"; exit 1; }; done'
  check "duckdb pin"                 "make venv" py_pin duckdb duckdb
  check "graphify pin"               "make venv" py_pin graphifyy graphify
  check "knowledge graph, no local paths" "make graph" graph
  check "Node version for BLA and REA" "install Node 24.22.1 or later in the 24 line" node_ok
  check "BLA doctor handshake"       "needs the Node fix first; then see the output above" npx -y "bla-agents@$(lock bla version)" doctor --verify-handshake
  check "PMU counters readable"      "sudo sysctl kernel.perf_event_paranoid=1" pmu
  check "work is committed"          "commit the M0 files" committed
fi
echo
if ((fails)); then echo "M0: $fails check(s) failed"; exit 1; fi
if [[ ${1:-} == --repo-only ]]; then echo "Repository checks passed (not an M0 pass)"; else echo "M0: all checks passed"; fi
