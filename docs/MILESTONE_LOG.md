# Milestone log

Append-only. Newest entry last.

## 2026-12-23: M0 started (gate not yet passed)

- Git commit: none yet
- `versions.lock` SHA-256: 706f9c3870226c2dd93d7fcfa802e29113d315e85d46173a3f5cfc631daa9727
- Benchmarked binaries: none
- Open items: see the output of `make m0-doctor`

## 2026-12-23: M0 in progress (gate not yet passed)

- Git commit: 48e4f28070dcf9115466a7b0ed1944c5a93624f0, plus the uncommitted Node change below
- `versions.lock` SHA-256: ae29e2c348a1a08b4207e602241bc55e677f721e4657eed19a77b48cd0e5d76f
- Benchmarked binaries: none
- Node 24.24.0 is now pinned by checksum and installed in `.tools/node` by `make node`.
- BLA setup and handshake succeeded in a temporary home folder on that Node. BLA is not yet registered in the real one, so its gate check stays open.
- BLA's doctor also fails if VS Code's user `mcp.json` is an empty file; `{}` fixes it.
- Open: BLA registration, `perf_event_paranoid`

## 2026-12-23: M0 gate passed

- Git commit: 0126a87ef51ad7c6087d95eb3d8c28b82ee2a9d4
- `versions.lock` SHA-256: ae29e2c348a1a08b4207e602241bc55e677f721e4657eed19a77b48cd0e5d76f
- Benchmarked binaries: none
- Gate: `scripts/verify_m0.sh` exited 0 with 12 of 12 checks passing. No check was skipped or removed.
- Host: `perf_event_paranoid` is 1 (resets on reboot). All five P-core counters read at 100% running time.
- Quarantined runs: none
- Open unknowns:
  - Geant4 11.5.0 with VecGeom 2.3.0 has not been built yet.
  - Rattle needs a host with about 32 GiB of memory to bootstrap, before M2.
  - Parity thresholds are still `proposed`.
  - The registered BLA MCP server starts with the system Node, which is too old for some of its engines. Fix before M3.

## 2026-12-23: M1 gate passed

- Git commit: 27c170501bb31a170d16b05c59b37b6db58856f4 (all capped sweeps); f8030d1 for the energy comparison
- `versions.lock` SHA-256: ae29e2c348a1a08b4207e602241bc55e677f721e4657eed19a77b48cd0e5d76f
- Gate: `scripts/verify_m1.sh` exited 0 with 7 of 7 checks passing. No check was skipped and no threshold was loosened.
- Host: i5-14400, one P-core, governor `performance`, clock capped at 4.0 GHz

SHA-256 of the benchmarked binaries:

```text
4194e200b46be3b35b07d5a7bef4b5cfcf4553c3763f0b8d84a709f30e923e65  exampleB4a (g4_o2_native)
1f4c6c705979f714dd7aa2b21c950d3877192318a9be47267c0a594ae5aa2969  raybox_micro (g4_o2_native)
6687509080294fcbd339ba4904c7ef7cec3e94c346ed57193f2eaadd58fd274a  libs: libG4geometry.so (g4_o2_native)
f24bd3c6680f39471611194ed597107b8ade6033e013bd1d2b27eb0bc297202f  exampleB4a (g4_o3_lto)
909e19681e93036453c6d52cc1697b4d21ed37f1f0be0d78c6b1fe24f56bd183  raybox_micro (g4_o3_lto)
b9fb81fae2ecefb265d7376b10af0c13ea04fe201ebae5e2054ded157817933a  libs: libG4geometry.so (g4_o3_lto)
4e1277433023137d4c099735959871fc6614d2f98062769eff1f8b0d291e23b6  exampleB4a (g4_vecgeom)
4ce54a48ec6cdf2b464322262d1a2f60ce0cd4ef75510b62e80e269b8f4b1128  raybox_micro (g4_vecgeom)
27effd400e85a30dc1e9bc36a0e1a40b31ab66bf706d4772b35569b19e494394  libs: libG4geometry.so (g4_vecgeom)
```

Correctness against `g4_o2_native`:

- Distances: both other variants are bit-identical on all 4,096 rays.
- Energy, 200,000 events: `g4_vecgeom` is identical event by event. `g4_o3_lto` differs by -0.005% (Eabs) and +0.026% (Egap), with 90% intervals inside +/-0.23%.

Timing at the capped clock. Medians, and the mean paired difference in time from `g4_o2_native` with its 95% interval:

| Variant | `raybox_micro` | Difference | `b4_full` | Difference |
| :--- | ---: | ---: | ---: | ---: |
| `g4_o2_native` | 4.89 ns/call | | 0.860 ms/event | |
| `g4_o3_lto` | 5.01 ns/call | +2.6% (+1.6 to +3.5) | 0.832 ms/event | -2.8% (-5.8 to +0.3) |
| `g4_vecgeom` | 8.42 ns/call | +72.2% (+71.2 to +73.1) | 0.877 ms/event | +1.9% (0.0 to +3.7) |

Quarantined: three runs from two earlier `raybox_micro` sweeps at an uncapped clock. One had a single slow round. Two had turbo changes, which led to the clock cap. An earlier uncapped `b4_full` sweep passed and showed `g4_o3_lto` 4.7% faster (2.4 to 7.0).

Open unknowns:

- The size of the LTO gain on `b4_full` is uncertain: the two sweeps give 4.7% and 2.8%, and the capped interval includes zero.
- Code and stack placement matter. With address randomization off, `g4_vecgeom` took about 10% more cycles in a quick test.
- The ray set repeats, so branch prediction is better than in real tracking.
- Rattle needs a host with about 32 GiB of memory to bootstrap, before M2.
