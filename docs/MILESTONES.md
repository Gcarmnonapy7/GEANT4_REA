# Milestones

One milestone at a time. Each ends when `scripts/verify_m<N>.sh` exits 0, the log entry is written, and the summary has been reviewed. These definitions were drafted from `CLAUDE.md`.

Tools are gated by the first milestone that needs them (`needed_by` in `versions.lock`).

## M0: Foundation

**Work:** repository layout, pinned versions, JSON schemas, project-local Python tools, code knowledge graph, host readiness.

**Exit gate:**
- Layout, lock file and schemas are valid, and the schemas reject mislabelled `proof_status` values.
- GCC, Node, DuckDB and Graphify match `versions.lock`.
- `bla-agents doctor --verify-handshake` succeeds.
- `perf` reads all five counters on a P-core.
- The work is committed.

## M1: Geant4 baselines and oracle

**Prerequisites:** Geant4 11.5.0 source and VecGeom 2.3.0; host prepared for sweeps (performance governor, free memory).

**Work:**
- CMake presets for `g4_o2_native`, `g4_o3_lto` and `g4_vecgeom`. The flags must apply to the Geant4 libraries as well as the example, because `G4Box` lives in the libraries.
- Locked macros with fixed event counts and seeds (`/random/setSeeds`), run serially. Timed runs subtract a short run, to remove startup.
- A separate untimed run of 200,000 events per variant for the energy comparison.
- Oracle: a fixed ray set and the resulting `G4Box::DistanceToIn` values, written as hexadecimal floats so no precision is lost.
- `raybox_micro` harness for the Geant4 variants, and `sweep.py` for both workloads.
- Confirm `pipeline/lakehouse/thresholds.json` before the first recorded sweep, then set its status to `locked`.

**Exit gate:**
- All three variants build, and their hashes are logged.
- The oracle is byte-identical across two runs and covers hits, misses, inside starts, axis-parallel rays and surface starts.
- Every sweep has complete counters; noisy runs are quarantined with a reason.
- Energy deposits pass the parity threshold.

## M2: Verified Rattle kernel

**Prerequisites:** a Rattle compiler built from the pinned commit. There is no prebuilt release. Upstream states 4 to 6 hours on 12 cores with 32 GiB of memory to bootstrap, and 16 GiB to use it. Decide where to bootstrap before M2 starts.

**Work:**
- Specification first, then contracts, then the kernel and its proofs.
- State the floating-point claim precisely: what is proved about the `f64` result, and what is only tested against the oracle.
- Rattle's backend theorem covers programs without foreign code. The verified target is therefore a standalone executable that reads rays and writes distances, not a library called from C++.
- `docs/kernels/raybox.md` links the Geant4 source, the contracts and the parity tables.

**Exit gate:**
- `bazel build` of the kernel succeeds with proofs on, and no proof holes or `--unproved` builds are present.
- Output matches the oracle within the locked threshold.
- `rattle_verified` has a `raybox_micro` sweep that passes the quality gates.

## M3: Red-versus-blue audit

**Prerequisites:** Ghidra 12.2 and `rea-agents` at the pinned version.

**Work:**
- REA audit of `rattle_verified` and one Geant4 target.
- BLA hardening of a copy in `build/bla-target/`: dry run, then the mirror in `.bla-hardened/`.
- Confirm that the hardened executable still runs and matches the oracle, then repeat the REA audit and the sweep.
- Report what BLA actually changed in the ELF. If the code section is unchanged, say so.

**Exit gate:**
- All audit and hardening records validate against `schemas/`.
- The SHA-256 of `rattle_verified` is unchanged from M2.
- Every hardened record carries `invalidated_post_shield`.

## M4: Lakehouse marts

**Work:** Bronze to Silver to Gold SQL, quality gates, dashboard, and a compact `sample_lakehouse/`.

**Exit gate:**
- All four quality gates pass, and each is shown to fail on a deliberately bad input.
- Running the transforms twice leaves row counts unchanged.
- `b4_full` and `raybox_micro` are never compared in one speed-up figure.
- The sample data contains no local paths or host identifiers.
