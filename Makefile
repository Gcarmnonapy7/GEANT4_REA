.PHONY: help venv node graph check m1-build m1-record m0-doctor m1-sweep m2-prove m3-audit m4-marts
.DEFAULT_GOAL := help

help:
	@echo "venv       install project-local Python tools into .venv"
	@echo "node       install the pinned Node into .tools/node"
	@echo "graph      rebuild the code-only knowledge graph"
	@echo "check      repository checks only (not a milestone gate)"
	@echo "m0-doctor  M0 exit gate"
	@echo "m1-build   build Geant4 and the example for all variants (about 30 minutes)"
	@echo "m1-record  record the energy comparison and both timed sweeps"
	@echo "m1-sweep   M1 exit gate"
	@echo "m2-prove m3-audit m4-marts   not implemented; each currently fails"

venv:
	uv venv --allow-existing --python 3.12 .venv
	uv pip install --python .venv/bin/python -r requirements.txt

node:
	./scripts/install_node.sh

graph:
	.venv/bin/graphify extract . --code-only
	.venv/bin/graphify cluster-only . --no-label

check:
	./scripts/verify_m0.sh --repo-only

m0-doctor:
	./scripts/verify_m0.sh

m1-build:
	for v in g4_o2_native g4_vecgeom g4_o3_lto; do ./scripts/build_geant4.sh $$v || exit 1; done
	./scripts/build_sim.sh

m1-record:
	.venv/bin/python pipeline/runner/parity.py
	.venv/bin/python pipeline/runner/sweep.py raybox_micro --rounds 15
	.venv/bin/python pipeline/runner/sweep.py b4_full

m1-sweep:
	./scripts/verify_m1.sh
m2-prove:
	./scripts/verify_m2.sh
m3-audit:
	./scripts/verify_m3.sh
m4-marts:
	./scripts/verify_m4.sh
