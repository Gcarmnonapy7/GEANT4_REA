#!/usr/bin/env python3
"""Untimed energy-parity runs: 200,000 events per variant in 4 chunks, 12 processes at once, written to Bronze."""
import datetime
import json
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

from sweep import ROOT, SIM, VARIANTS, clean_env, libraries_sha256, sh, sha256

CHUNKS = 4


def main() -> None:
    if sh("git", "status", "--porcelain"):
        sys.exit("uncommitted changes: a recorded run must match a commit")
    macro = SIM / "macros/b4_parity.mac"
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with tempfile.TemporaryDirectory(dir=ROOT / "build") as tmp:
        template = macro.read_text()
        jobs = {}
        for v in VARIANTS:
            for chunk in range(1, CHUNKS + 1):
                cwd = Path(tmp) / f"{v}-{chunk}"
                cwd.mkdir()
                (cwd / "run.mac").write_text(template.replace("20261223 {chunk}", f"20261223 {chunk}"))
                log = (cwd / "log").open("w")
                jobs[cwd] = subprocess.Popen(["nice", ROOT / f"build/sim/{v}/exampleB4a", "-m", "run.mac"], cwd=cwd, stdout=log, stderr=log, env=clean_env())
        for cwd, job in jobs.items():
            if job.wait():
                sys.exit(f"{cwd.name} failed:\n{(cwd / 'log').read_text()[-2000:]}")
        for v in VARIANTS:
            run_id = str(uuid.uuid4())
            out = ROOT / f"lakehouse/bronze/geant4_scoring/run_id={run_id}"
            out.mkdir(parents=True)
            (out / "events.csv").write_text("".join((Path(tmp) / f"{v}-{c}" / "B4_nt_B4.csv").read_text() for c in range(1, CHUNKS + 1)))
            (out / "run_info.json").write_text(json.dumps({"purpose": "parity", "macro": macro.name, "libraries_sha256": libraries_sha256(v)}) + "\n")
            (out / "run_manifest.json").write_text(json.dumps({
                "run_id": run_id, "git_sha": sh("git", "rev-parse", "HEAD"), "versions_lock_hash": sha256(ROOT / "versions.lock"),
                "binary_sha256": sha256(ROOT / f"build/sim/{v}/exampleB4a"), "ingested_at": now, "variant_id": v,
                "workload": "b4_full", "proof_status": "none"}, indent=2) + "\n")
            print(f"{v}: {run_id}")


if __name__ == "__main__":
    main()
