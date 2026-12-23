# CLAUDE.md — geant4-bench-lab

## 1. Project Mission & Experimental Matrix

`geant4-bench-lab` is an open-source, x86-64 Linux (AVX2) research benchmark measuring a three-way systems trade-off on a Geant4 particle-transport hotspot (`Example B4` calorimeter geometry kernel):

1. **Performance:** Geant4 C++ (`-O2`, `-O3 -march=native -flto`, `VecGeom`) vs. Rattle native x86-64 ELF.
2. **Formal Correctness:** End-to-end Rattle + AnTT proofs carried down to emitted x86-64 Linux ELF bytes.
3. **Adversarial RE Resilience:** Unprotected ELF vs. BLA-hardened ELF audited via REA (Ghidra + GDB).

All experimental outputs land in a local **Bronze -> Silver -> Gold Parquet + DuckDB Lakehouse**.

### Controlled Experimental Variants

| Variant ID | Target | Toolchain / Flags | Expected `proof_status` |
| :--- | :--- | :--- | :--- |
| `g4_o2_native` | Geant4 `Example B4` (`G4Box`) | `g++ -O2` (baseline) | `none` |
| `g4_o3_lto` | Geant4 `Example B4` (`G4Box`) | `g++ -O3 -march=native -flto` | `none` |
| `g4_vecgeom` | Geant4 `Example B4` (VecGeom) | `GEANT4_USE_USOLIDS=ALL` | `none` |
| `rattle_verified` | Rattle ray-box `DistanceToIn` ELF | Rattle + AnTT (Bazel) | `verified` |
| `rattle_bla_hardened` | Hardened copy of `rattle_verified` | `bla-agents@3.10.20 harden` (`bankrupt`) | `invalidated_post_shield` |

### Workloads

- `b4_full`: the complete `Example B4a` simulation. Geant4 variants only.
- `raybox_micro`: the same fixed ray set fed to each variant's ray-box `DistanceToIn`. All variants.

Tag every run with its workload. Compare Rattle with Geant4 on `raybox_micro` only, and never mix the two workloads in one speed-up figure. Repeat the ray set at two or more repeat counts and use the slope, so that startup and I/O cost cancel out.

---

## 2. Repository Layout

```text
geant4-bench-lab/
├── CLAUDE.md                    # This specification
├── versions.lock                # Pinned commits/versions (Geant4, Rattle SHA, REA, BLA, GCC)
├── Makefile                     # Standard targets (m0-doctor, m1-sweep, m2-prove, m3-audit, m4-marts)
├── .graphifyignore              # Excludes build/, bazel-*/, lakehouse/, third_party/, geant4-ref/
├── .graphifyrc                  # Maps .h/.hh/.icc to cpp for tree-sitter
├── schemas/                     # JSON Schemas (rea_audit.schema.json, bla_report.schema.json, run_manifest.schema.json)
├── docs/
│   ├── MILESTONES.md            # Detailed M0–M4 work packages
│   ├── MILESTONE_LOG.md         # Append-only audit log (git SHA, binary SHA-256, gate results)
│   └── kernels/                 # Architecture specs linking Geant4 C++ solids <-> Rattle .rt/AnTT
├── sim/geant4-b4/               # Example B4 CMake presets, locked macro, ray-dump oracle harness
├── kernels/rattle-geom/         # Rattle kernel (strict src/, specs/, proofs/, lemmas/ layout)
├── pipeline/
│   ├── runner/                  # sweep.py (CPU pinning, perf stat -j, host metadata capture)
│   ├── lakehouse/               # DuckDB SQL models (bronze -> silver -> gold) + quality assertions
│   └── dashboards/              # Grafana JSON / SQL notebooks reading gold/*.parquet
├── lakehouse/                   # Local working Lakehouse (gitignored; Bronze/Silver/Gold)
├── sample_lakehouse/            # Compact pre-built Parquet snapshot committed for 60s zero-build demo
├── graphify-out/                # Committed knowledge graph (graph.json, GRAPH_REPORT.md, graph.html)
└── scripts/                     # verify_m0.sh .. verify_m4.sh automated exit gates
```

---

## 3. Core Commands

```bash
# Knowledge Graph (Graphify)
graphify query "<question>"
graphify path <node_a> <node_b>

# Project-local Python tools (the PyPI package is `graphifyy`, two y's; the command is `graphify`)
make venv && source .venv/bin/activate
make node && export PATH="$PWD/.tools/node/bin:$PATH"   # pinned Node, needed by BLA and REA
make graph               # rebuild the code-only graph

# Tool Health & Verification Gates
npx -y bla-agents@3.10.20 doctor --verify-handshake
./scripts/verify_m0.sh   # Replace m0 with current milestone (m0..m4)

# BLA Safe Hardening Workflow (always dry-run first on an isolated copy)
npx -y bla-agents@3.10.20 harden build/bla-target --dry-run
npx -y bla-agents@3.10.20 harden build/bla-target   # writes the .bla-hardened/ mirror; never use --apply, which overwrites the input

# DuckDB Lakehouse Checks
# needs the DuckDB CLI; `make venv` installs only the Python module
duckdb lakehouse/bench.duckdb < pipeline/lakehouse/silver_transform.sql
duckdb lakehouse/bench.duckdb < pipeline/lakehouse/quality_gates.sql
```

---

## 4. Knowledge Graph Navigation Rules (Graphify)

- **Graph before grep:** At the start of every session and before exploring raw C++, Python, or SQL files, read `docs/MILESTONE_LOG.md` and query `graphify-out/graph.json` using `graphify query` or `graphify path`.
- **Check edge provenance:** Treat `EXTRACTED` (tree-sitter AST) edges as ground truth. Independently verify any `INFERRED` edge directly in source files before modifying CMake flags, SQL schemas, or Rattle contracts.
- **Bridge experimental languages via docs:** Tree-sitter does not natively parse `.rt` or `.antt` files. Whenever a Rattle kernel contract or proof changes, update `docs/kernels/<kernel>.md` and run `/graphify .` so Graphify's semantic pass links Geant4 C++ headers, Rattle contracts, and DuckDB parity tables.
- **Keep the index clean:** Never remove exclusions from `.graphifyignore` (`build/`, `bazel-*/`, `lakehouse/`, `third_party/`, `geant4-ref/`). Never commit local machine paths inside `graphify-out/graph.json`.

---

## 5. Simulation & Profiling Rules (Geant4 + Linux `perf`)

- **Locked workload:** Never alter the `Example B4` macro event count, geometry dimensions, or PRNG seed across variants in the same benchmark sweep.
- **CPU isolation:** Run all timed sweeps pinned to fixed core(s) via `taskset`, with warm-up iterations discarded before recording repeated measurement rounds.
- **Hybrid CPUs:** On hosts with P-cores and E-cores, pin to one P-core, keep its SMT sibling idle, and use `cpu_core/<event>/` names. Never mix core types within a sweep, and record the core type in the host metadata.
- **Host preparation:** Before a sweep, set `kernel.perf_event_paranoid` to 1 or lower and the CPU governor to `performance`, cap the clock at a speed the CPU can hold (`cpupower frequency-set -u 4.0GHz` on the i5-14400) so that turbo does not vary between rounds, and close other programs. These need sudo, so ask the user to do them.
- **Hardware counter collection:** Capture Linux PMU metrics using `perf stat -j` with grouped counters (`{cycles,instructions}`, `branch-misses`, `L1-dcache-load-misses`, `LLC-load-misses`) to minimize PMU multiplexing drift.
- **Deterministic oracle:** Export a deterministic ray-intersection CSV from Geant4 (`G4Box::DistanceToIn`) during M1 so M2 Rattle kernels can be verified against exact ground truth without Monte Carlo noise.

---

## 6. Formal Verification Rules (Rattle + AnTT)

- **Load official skills:** Follow the `rattle` and `antt` Agent Skills installed in `.claude/skills/` (sourced from `third_party/rattle/skills/`).
- **Mandatory directory separation** inside `kernels/rattle-geom/`:
  - `src/` — Rattle (`.rt`) kernel code with `requires` / `ensures` contracts and loop invariants.
  - `specs/` — AnTT mathematical specifications (**must NOT depend on `proofs/`**).
  - `proofs/` — AnTT proofs discharging all MIR and machine-code obligations.
  - `lemmas/` — Reusable helper lemmas.
- **Contracts first:** Write `specs/` and `requires`/`ensures` clauses BEFORE writing implementation code.
- **Zero proof-relaxation policy:** If an AnTT proof obligation fails, fix the implementation or strengthen the invariant. **NEVER weaken a contract, delete an assertion, or admit proof holes** to force a build to pass.
- **No unproved benchmarks:** Rattle provides no safety or correctness guarantees when compiled without proofs. Never ingest benchmark numbers from an unproved Rattle build into the Lakehouse.
- **FFI boundary:** Rattle's backend theorem covers only programs without foreign code, so `rattle_verified` is a standalone executable. Keep all C/harness glue in a separate process in the runner.
- **Building the compiler:** Rattle has no prebuilt release. Bootstrapping needs about 32 GiB of memory and 4-6 hours on 12 cores; do not start it on a smaller host without asking.

---

## 7. Red-vs-Blue Binary Audit Rules (REA + BLA)

- **Strict binary scope:** Run REA (Ghidra + GDB) and BLA **ONLY** on binaries compiled inside `./build/` or `./bazel-bin/` owned by this repository. Never target third-party or system binaries.
- **REA session discipline:**
  - Point REA at a single compiled target (`exampleB4a`, a single Geant4 `.so`, or `rattle_verified`) rather than an entire build tree, and keep a single live MCP session open so Ghidra does not re-import on every call.
  - Raise `REA_GHIDRA_STARTUP_TIMEOUT_MS` when analyzing C++ Geant4 targets.
  - Every REA audit MUST emit valid JSON conforming to `schemas/rea_audit.schema.json`: `binary_sha256`, `variant_id`, `demangled_symbol`, `instruction_count`, `indirect_vtable_calls`, `scalar_fp_ops`, `packed_avx2_ops`, `mcp_tool_calls`, `analysis_wall_sec`, `estimated_tokens`, `evidence` (cited addresses/symbols), and `unknowns`.
- **BLA control-binary isolation:**
  - **NEVER** run `bla-agents` directly on source files or overwrite `rattle_verified` in place.
  - Copy `rattle_verified` into `build/bla-target/`, run `--dry-run` first, log coverage limits and plaintext survivors, then harden into `.bla-hardened/` (`bankrupt` profile) and verify with `bla_verify`.
  - Tag every BLA-hardened Rattle telemetry record with `proof_status = "invalidated_post_shield"` because post-build ELF mutation invalidates Rattle's emitted-byte theorem.

---

## 8. Data Engineering & Lakehouse Contracts

### Medallion Layers (`lakehouse/`)
- **Bronze (`lakehouse/bronze/<source>/run_id=<uuid>/`):** Immutable raw drops for all 5 streams (`perf_pmu`, `geant4_scoring`, `rea_assembly`, `bla_defense`, `graphify_nodes`) plus `run_manifest.json` (`run_id`, `git_sha`, `versions_lock_hash`, `binary_sha256`, `ingested_at`). Never mutate Bronze files in place.
- **Silver (`lakehouse/silver/`):** Strongly typed, deduplicated Parquet tables (`pmu_events`, `sim_runs`, `assembly_profiles`, `bla_defense_reports`, `source_graph_nodes`) with normalized units (`ns`, `MeV`).
- **Gold (`lakehouse/gold/`):** Dimensional Star Schema (`dim_build_config`, `dim_hardware_env`, `dim_symbol`, `fact_perf_runs`, `mart_optimization_impact`) ready for DuckDB queries and Grafana/Power BI dashboards.

### Mandatory Bronze -> Silver Quality Gates
Do NOT promote a run to Gold unless all four checks pass:
1. **PMU Completeness:** Zero null values in `cycles`, `instructions`, `branch-misses`, and `LLC-load-misses`. Fail loudly if Linux `perf_event_paranoid` blocks collection.
2. **Noise & Thermal Quarantine:** Coefficient of variation across repeated rounds must be `<= 5.0%` with no CPU governor frequency drop. Quarantine failing runs with a `quarantine_reason` rather than silently dropping or averaging them.
3. **Physics & Numerical Parity:**
   - Geant4 `g4_o3_lto` and `g4_vecgeom` mean energy deposits (`Eabs`, `Egap`) must remain statistically consistent with `g4_o2_native`, using the equivalence test in `pipeline/lakehouse/thresholds.json`.
   - Rattle `DistanceToIn` outputs must match the Geant4 ray-dump oracle within `distance_parity` in `pipeline/lakehouse/thresholds.json`.
   - Fix the thresholds before the first recorded sweep. Never loosen them to make a run pass.
4. **Idempotent Lineage:** Track processed files in `pipeline_manifest` (`run_id`, `source_file`, `file_sha256`, `row_count`, `status`) so re-running Silver/Gold transforms never duplicates rows.

---

## 9. Milestone Execution Protocol

Work strictly one milestone at a time (`M0` -> `M1` -> `M2` -> `M3` -> `M4`) as defined in `docs/MILESTONES.md`.

Before declaring any milestone complete:
1. Run `./scripts/verify_m<N>.sh` and confirm exit code `0`.
2. Verify no tests, schema checks, or AnTT proof obligations were skipped, weakened, or deleted.
3. Append a dated entry to `docs/MILESTONE_LOG.md` recording:
   - Git commit SHA and `versions.lock` hash
   - SHA-256 digests of all benchmarked binaries
   - Key measured metrics and any quarantined runs or open unknowns
4. Stop and present the verification summary before starting the next milestone.

---

## 10. Licensing, Safety & Open-Source Hygiene

- **Original code & pipelines:** Licensed under **Apache-2.0** (compatible with Rattle's Apache-2.0 license).
- **Geant4 attribution:** Preserve original Geant4 Software License notices in `sim/geant4-b4/` and credit Geant4 in `README.md` and any published benchmark results. Never use the "Geant4" name to imply endorsement.
- **Required README disclaimers:**
  - Explicitly note that Anthropic's Rattle is an unmaintained, non-security-audited research preview used strictly for empirical benchmarking.
  - Explicitly state that BLA is used solely on self-compiled binaries to measure counter-RE cost vs. runtime overhead, not as cryptographic secrecy.
- **Public artifact hygiene:** Before committing `sample_lakehouse/` or `graphify-out/`, strip local absolute paths (e.g., `/home/<user>/...`) and host-specific sensitive identifiers.
