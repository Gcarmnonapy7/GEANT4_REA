#!/usr/bin/env python3
"""Repository checks for M0: lock file, thresholds, and schemas (including that bad records are rejected)."""
import json
import sys
import tomllib
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
SHA = "a" * 64
RUN = "00000000-0000-4000-8000-000000000000"

GOOD = {
    "rea_audit": {
        "binary_sha256": SHA, "variant_id": "rattle_verified", "demangled_symbol": "distance_to_in",
        "instruction_count": 1, "indirect_vtable_calls": 0, "scalar_fp_ops": 1, "packed_avx2_ops": 0,
        "mcp_tool_calls": 1, "analysis_wall_sec": 1.5, "estimated_tokens": 10,
        "evidence": [{"address": "0x401000", "claim": "entry"}], "unknowns": [],
    },
    "bla_report": {
        "run_id": RUN, "variant_id": "rattle_bla_hardened", "proof_status": "invalidated_post_shield",
        "bla_version": "3.10.20", "profile": "bankrupt", "input_sha256": SHA, "output_sha256": "b" * 64,
        "input_bytes": 1, "output_bytes": 2, "dry_run_completed": True, "overall_success": True,
        "verify_passed": True, "coverage_limits": [], "plaintext_survivors": [],
    },
    "run_manifest": {
        "run_id": RUN, "git_sha": "c" * 40, "versions_lock_hash": SHA, "binary_sha256": SHA,
        "ingested_at": "2026-01-01T00:00:00Z", "variant_id": "rattle_verified",
        "workload": "raybox_micro", "proof_status": "verified",
    },
}
BAD = [
    ("rea_audit", {"evidence": []}),
    ("rea_audit", {"binary_sha256": "xyz"}),
    ("bla_report", {"proof_status": "verified"}),
    ("bla_report", {"dry_run_completed": False}),
    ("run_manifest", {"variant_id": "rattle_bla_hardened"}),  # still claims "verified"
    ("run_manifest", {"variant_id": "g4_o2_native"}),
    ("run_manifest", {"workload": "b4_full"}),  # Rattle has no full B4 run
]


def main() -> int:
    errors = []
    lock = tomllib.loads((ROOT / "versions.lock").read_text())
    missing = {"gcc", "node", "bla", "graphify", "duckdb", "geant4", "vecgeom", "rattle", "rea", "ghidra"} - set(lock)
    if missing:
        errors.append(f"versions.lock is missing: {sorted(missing)}")
    json.loads((ROOT / "pipeline/lakehouse/thresholds.json").read_text())

    validators = {}
    for name, record in GOOD.items():
        schema = json.loads((ROOT / f"schemas/{name}.schema.json").read_text())
        Draft202012Validator.check_schema(schema)
        validators[name] = Draft202012Validator(schema)
        errors += [f"{name} rejects a valid record: {e.message}" for e in validators[name].iter_errors(record)]
        for key in record:
            if validators[name].is_valid({k: v for k, v in record.items() if k != key}):
                errors.append(f"{name} accepts a record without {key}")
    for name, change in BAD:
        if validators[name].is_valid(GOOD[name] | change):
            errors.append(f"{name} accepts bad record {change}")

    for e in errors:
        print(f"  {e}", file=sys.stderr)
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())
