# geant4-bench-lab

A research benchmark that compares three properties of one particle-transport hotspot, the ray-box distance calculation used by the Geant4 `Example B4` calorimeter:

1. **Performance:** Geant4 C++ builds against a formally verified Rattle kernel.
2. **Correctness:** Rattle and AnTT proofs that reach the emitted x86-64 executable.
3. **Resistance to reverse engineering:** the same executable before and after hardening with BLA, audited with REA.

**Status:** the Geant4 baselines (M1) are done. The Rattle kernel (M2) has not been started, so there is no Rattle comparison yet.

## Baseline results

Geant4 11.5.0 on one P-core of an Intel i5-14400, capped at 4.0 GHz.

| Build | Box distance alone | Full `Example B4a` |
| :--- | ---: | ---: |
| `-O2` | 4.89 ns per call | 0.860 ms per event |
| `-O3 -march=native -flto` | 5.01 ns per call | 0.832 ms per event |
| `-O2` with VecGeom 2.3.0 solids | 8.42 ns per call | 0.877 ms per event |

All three builds return bit-identical distances on 4,096 test rays, and their energy deposits agree within 0.03% over 200,000 events. VecGeom's extra cost per call is clear, but the full-simulation differences are about the size of the measurement uncertainty. These figures describe one small kernel and one example, not Geant4 or VecGeom in general. Intervals and caveats are in the [milestone log](docs/MILESTONE_LOG.md) and [kernel notes](docs/kernels/raybox.md).

## Getting started

Requires x86-64 Linux with AVX2, GCC 13.3, CMake, `perf`, GDB, and [uv](https://docs.astral.sh/uv/).

```bash
make venv       # Python tools, installed into .venv
make node       # the pinned Node, installed into .tools
make check      # repository checks only
make m0-doctor  # full M0 gate, including the tools and hardware counters
make m1-build   # download the pinned sources first; see below
make m1-record  # energy comparison and timed sweeps
make m1-sweep   # M1 gate
```

Sources for `m1-build`:

```bash
git clone --depth 1 --branch v11.5.0 https://github.com/Geant4/geant4 geant4-ref/geant4
git clone --depth 1 --branch v2.3.0 https://gitlab.cern.ch/VecGeom/VecGeom.git third_party/VecGeom
```

The work plan is in [docs/MILESTONES.md](docs/MILESTONES.md), pinned versions are in [versions.lock](versions.lock), and progress is in [docs/MILESTONE_LOG.md](docs/MILESTONE_LOG.md).

## Disclaimers

- **Rattle** is an unmaintained research preview from Anthropic that has not been security audited. It is used here strictly for empirical benchmarking.
- **BLA** is applied only to binaries compiled by this repository, to measure the cost of reverse engineering against runtime overhead. It does not provide cryptographic secrecy. Hardening changes the executable, so Rattle's proof no longer applies to the hardened copy.
- **Geant4** is developed by the [Geant4 Collaboration](https://geant4.web.cern.ch). This project is independent and is not endorsed by the Collaboration. Geant4 code keeps its original Geant4 Software License notices.

## License

Original code is licensed under [Apache-2.0](LICENSE).
