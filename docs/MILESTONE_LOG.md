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
