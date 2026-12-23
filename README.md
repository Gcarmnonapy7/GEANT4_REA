# geant4-bench-lab

A research benchmark that compares three properties of one particle-transport hotspot, the ray-box distance calculation used by the Geant4 `Example B4` calorimeter:

1. **Performance:** Geant4 C++ builds against a formally verified Rattle kernel.
2. **Correctness:** Rattle and AnTT proofs that reach the emitted x86-64 executable.
3. **Resistance to reverse engineering:** the same executable before and after hardening with BLA, audited with REA.

**Status:** milestone M1, Geant4 baselines, in progress. There are no published benchmark results yet.

## Getting started

Requires x86-64 Linux with AVX2, GCC 13.3, CMake, `perf`, GDB, and [uv](https://docs.astral.sh/uv/).

```bash
make venv       # Python tools, installed into .venv
make node       # the pinned Node, installed into .tools
make check      # repository checks only
make m0-doctor  # full M0 gate, including the tools and hardware counters
```

The work plan is in [docs/MILESTONES.md](docs/MILESTONES.md), pinned versions are in [versions.lock](versions.lock), and progress is in [docs/MILESTONE_LOG.md](docs/MILESTONE_LOG.md).

## Disclaimers

- **Rattle** is an unmaintained research preview from Anthropic that has not been security audited. It is used here strictly for empirical benchmarking.
- **BLA** is applied only to binaries compiled by this repository, to measure the cost of reverse engineering against runtime overhead. It does not provide cryptographic secrecy. Hardening changes the executable, so Rattle's proof no longer applies to the hardened copy.
- **Geant4** is developed by the [Geant4 Collaboration](https://geant4.web.cern.ch). This project is independent and is not endorsed by the Collaboration. Geant4 code keeps its original Geant4 Software License notices.

## License

Original code is licensed under [Apache-2.0](LICENSE).
