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
