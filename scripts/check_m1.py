#!/usr/bin/env python3
"""M1 checks on oracle and Bronze runs. Usage: check_m1.py oracle | sweeps | energy"""
import csv
import json
import math
import statistics
import subprocess
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline/runner"))
from sweep import EVENTS, RAYS, VARIANTS, clean_env, libraries_sha256, sha256  # noqa: E402

LIMITS = json.loads((ROOT / "pipeline/lakehouse/thresholds.json").read_text())
BRONZE = ROOT / "lakehouse/bronze"
ORACLE = RAYS.with_name("oracle.csv")
BINARY = {"b4_full": "exampleB4a", "raybox_micro": "raybox_micro"}


def dump(variant: str) -> str:
    exe = ROOT / f"build/sim/{variant}/raybox_micro"
    return subprocess.run([exe, "dump", RAYS], check=True, capture_output=True, text=True, env=clean_env()).stdout


def oracle(errors: list[str]) -> None:
    text = ORACLE.read_text()
    if not dump("g4_o2_native") == dump("g4_o2_native") == text:
        errors.append("oracle.csv is not reproduced byte for byte by g4_o2_native")
    want = list(csv.DictReader(text.splitlines()))
    rays = list(csv.DictReader(RAYS.read_text().splitlines()))
    if [r["id"] for r in want] != [r["id"] for r in rays]:
        errors.append("oracle.csv and rays.csv do not match")
    classes = {(r["class"], r["distance"] == "inf") for r in want}
    for c in [("outside", False), ("outside", True), ("axis_parallel", False), ("axis_parallel", True), ("surface", False), ("surface", True)]:
        if c not in classes:
            errors.append(f"oracle has no {c[0]} {'miss' if c[1] else 'hit'}")
    if "inside" not in {c for c, _ in classes}:
        errors.append("oracle has no inside starts")

    lim = LIMITS["distance_parity"]
    for v in VARIANTS[1:]:
        got = list(csv.DictReader(dump(v).splitlines()))
        bad, worst, identical = {}, 0.0, 0
        for ray, w, g in zip(rays, want, got, strict=True):
            a, b = (math.inf if x["distance"] == "inf" else float.fromhex(x["distance"]) for x in (g, w))
            identical += a == b
            if math.isinf(a) != math.isinf(b):
                bad.setdefault(w["class"], []).append(w["id"])
            elif not math.isinf(b):
                worst = max(worst, abs(a - b))
                if abs(a - b) > max(lim["abs_mm"], lim["rel"] * abs(b)):
                    bad.setdefault(w["class"], []).append(w["id"])
        print(f"{v}: {identical}/{len(want)} bit-identical, largest difference {worst:.2g} mm, out of limits: "
              f"{ {k: len(x) for k, x in bad.items()} or 'none'}")
        surface = bad.pop("surface", [])
        if surface:
            print(f"  reported separately: {len(surface)} surface rays differ, e.g. ids {surface[:5]}")
        for k, ids in bad.items():
            errors.append(f"{v}: {len(ids)} {k} rays outside distance_parity, e.g. ids {ids[:5]}")


def runs(stream: str):
    schema = Draft202012Validator(json.loads((ROOT / "schemas/run_manifest.schema.json").read_text()))
    found = [(json.loads((d / "run_manifest.json").read_text()), d) for d in (BRONZE / stream).glob("run_id=*")]
    for m, d in sorted(found, key=lambda x: (x[0]["ingested_at"], x[0]["variant_id"])):  # oldest first
        schema.validate(m)
        yield d, m


def current(d: Path, m: dict) -> bool:
    """Whether a run used the executable and libraries that are built now."""
    info = json.loads(next(p for p in (d / "host.json", d / "run_info.json") if p.exists()).read_text())
    return (m["binary_sha256"] == sha256(ROOT / f"build/sim/{m['variant_id']}/{BINARY[m['workload']]}")
            and info["libraries_sha256"] == libraries_sha256(m["variant_id"]))


def sweeps(errors: list[str]) -> None:
    good = {}
    for d, m in runs("perf_pmu"):
        q = json.loads((d / "quality.json").read_text())
        rows = [json.loads(x) for x in (d / "perf.jsonl").read_text().splitlines()]
        incomplete = [e for e in EVENTS if any(r.get(e) is None for r in rows)]
        if q["quarantine_reason"]:
            print(f"quarantined {m['workload']} {m['variant_id']}: {q['quarantine_reason']}")
        elif incomplete:
            errors.append(f"{d.name}: missing {incomplete} but not quarantined")
        elif current(d, m):
            sweep = json.loads((d / "host.json").read_text())["sweep_id"]
            good.setdefault((m["workload"], sweep), {})[m["variant_id"]] = rows
    for w in BINARY:
        complete = [s for (work, _), s in good.items() if work == w and set(s) == set(VARIANTS)]
        if not complete:
            errors.append(f"no {w} sweep where all three current binaries passed")
        else:
            for v in VARIANTS:
                rows = complete[-1][v]
                print(f"{w} {v}: median {statistics.median(r['duration_ns'] for r in rows) / 1e9:.3f} s over {len(rows)} rounds")


def energy(errors: list[str]) -> None:
    lim = LIMITS["energy_parity"]
    data = {}
    for d, m in runs("geant4_scoring"):
        if json.loads((d / "run_info.json").read_text())["purpose"] == "parity" and current(d, m):
            rows = [x.split(",") for x in (d / "events.csv").read_text().splitlines() if x and not x.startswith("#")]
            data[m["variant_id"]] = {"Eabs": [float(r[0]) for r in rows], "Egap": [float(r[1]) for r in rows]}
    if set(data) != set(VARIANTS):
        errors.append(f"parity runs missing for {sorted(set(VARIANTS) - set(data))}")
        return
    z = statistics.NormalDist().inv_cdf(1 - lim["alpha"])
    for v in VARIANTS[1:]:
        for q in ("Eabs", "Egap"):
            x, ref = data[v][q], data["g4_o2_native"][q]
            mx, mr = statistics.fmean(x), statistics.fmean(ref)
            se = math.hypot(statistics.stdev(x) / math.sqrt(len(x)) / mr, mx * statistics.stdev(ref) / math.sqrt(len(ref)) / mr**2)
            lo, hi = mx / mr - 1 - z * se, mx / mr - 1 + z * se
            print(f"{v} {q}: {mx:.3f} vs {mr:.3f} MeV, difference {mx / mr - 1:+.3%} (90% CI {lo:+.3%} to {hi:+.3%})"
                  f"{' [identical events]' if x == ref else ''}")
            if max(-lo, hi) > lim["max_relative_difference"]:
                errors.append(f"{v} {q} is not shown to be within {lim['max_relative_difference']:.0%}")


if __name__ == "__main__":
    problems: list[str] = []
    {"oracle": oracle, "sweeps": sweeps, "energy": energy}[sys.argv[1]](problems)
    for e in problems:
        print(f"ERROR {e}")
    sys.exit(bool(problems))
