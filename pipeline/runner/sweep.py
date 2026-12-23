#!/usr/bin/env python3
"""Timed benchmark sweep: pins to one P-core, reads PMU counters with perf, and writes Bronze runs.

Rounds are interleaved across variants (A B C, A B C, ...), so slow drift affects all of them alike.
A sweep writes one Bronze run per variant. Failing runs are kept, with a quarantine_reason.

    sweep.py b4_full | raybox_micro [--rounds N] [--warmup N] [--cpu N] [--smoke]

--smoke skips the host checks and writes to build/smoke instead of the Lakehouse.
"""
import argparse
import datetime
import hashlib
import json
import os
import statistics
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SIM = ROOT / "sim/geant4-b4"
VARIANTS = ["g4_o2_native", "g4_o3_lto", "g4_vecgeom"]
RAYS = SIM / "raybox/rays.csv"
REPEATS = (4_000, 44_000)
EVENT_COUNTS = (200, 2_200)  # as in the two timing macros
# Every measurement is the difference between a short and a long run, which cancels startup and input cost.
EVENTS = ["cycles", "instructions", "branch-misses", "L1-dcache-load-misses", "LLC-load-misses"]


def sh(*cmd) -> str:
    return subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def read(path) -> str:
    return Path(path).read_text().strip()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def libraries_sha256(variant: str) -> str:
    """One digest over the Geant4 and VecGeom libraries the variant loads. The measured code lives there."""
    out = subprocess.run(["ldd", ROOT / f"build/sim/{variant}/exampleB4a"], check=True, capture_output=True, text=True).stdout
    libs = sorted({Path(x.split("=> ")[1].split(" (")[0]).resolve() for x in out.splitlines() if "/build/install/" in x})
    return hashlib.sha256("".join(f"{p.name} {sha256(p)}\n" for p in libs).encode()).hexdigest()


def sibling_of(cpu: int) -> int | None:
    ids = read(f"/sys/devices/system/cpu/cpu{cpu}/topology/thread_siblings_list").replace("-", ",").split(",")
    others = [int(i) for i in ids if int(i) != cpu]
    return others[0] if others else None


def cpu_ticks(cpu: int) -> tuple[int, int]:
    line = next(x for x in Path("/proc/stat").read_text().splitlines() if x.startswith(f"cpu{cpu} "))
    t = [int(x) for x in line.split()[1:9]]
    return sum(t) - t[3] - t[4], sum(t)  # busy, total


def host(cpu: int) -> dict:
    info = dict(x.split(":", 1) for x in read("/proc/cpuinfo").split("\n\n")[cpu].replace("\t", "").splitlines() if ":" in x)
    hybrid = Path("/sys/devices/cpu_core").exists()
    return {
        "cpu_model": info["model name"].strip(), "microcode": info["microcode"].strip(), "kernel": os.uname().release,
        "cpu": cpu, "smt_sibling": sibling_of(cpu), "core_type": "P-core" if hybrid else "uniform",
        "governor": read(f"/sys/devices/system/cpu/cpu{cpu}/cpufreq/scaling_governor"),
        "max_khz": int(read(f"/sys/devices/system/cpu/cpu{cpu}/cpufreq/scaling_max_freq")),
        "hardware_max_khz": int(read(f"/sys/devices/system/cpu/cpu{cpu}/cpufreq/cpuinfo_max_freq")),
        "perf_event_paranoid": int(read("/proc/sys/kernel/perf_event_paranoid")),
        "aslr": int(read("/proc/sys/kernel/randomize_va_space")),
        "gcc": sh("/usr/bin/g++", "-dumpfullversion"),
    }


def perf(cmd: list[str], cpu: int, cwd: Path) -> dict:
    pre, suf = ("cpu_core/", "/") if Path("/sys/devices/cpu_core").exists() else ("", "")
    ev = [f"{pre}{e}{suf}" for e in EVENTS]
    out = cwd / "perf.json"
    full = ["taskset", "-c", str(cpu), "perf", "stat", "-j", "-o", str(out), "-e", "{%s,%s}" % (ev[0], ev[1])]
    for e in ev[2:] + ["task-clock", "duration_time"]:
        full += ["-e", e]
    run = subprocess.run(full + ["--"] + cmd, cwd=cwd, capture_output=True, text=True, env=clean_env())
    if run.returncode:
        sys.exit(f"{cmd[0]} failed ({run.returncode}):\n{run.stderr[-2000:]}")
    row = {}
    for line in out.read_text().splitlines():
        if not line.startswith("{"):
            continue
        d = json.loads(line)
        name = d["event"].removeprefix("cpu_core/").removesuffix("/")
        try:
            row[name] = float(d["counter-value"])
        except ValueError:  # "<not counted>" or "<not supported>"
            row[name] = None
        row[f"{name}:running_pct"] = d.get("pcnt-running")
    task = row.pop("task-clock")
    row["duration_ns"] = row.pop("duration_time")
    row["task_clock_ms"] = task
    row["ghz"] = row["cycles"] / (task * 1e6) if row["cycles"] and task else None
    row["stdout_tail"] = run.stdout.strip().splitlines()[-1] if cmd[0].endswith("raybox_micro") else None
    return row


def clean_env() -> dict:
    """A fixed environment: its size shifts the stack, which can move timings. Includes the Geant4 data paths."""
    env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "HOME": "/tmp"}
    data = ROOT / "build/geant4-data"
    names = {"G4EMLOW": "G4LEDATA", "PhotonEvaporation": "G4LEVELGAMMADATA", "G4PARTICLEXS": "G4PARTICLEXSDATA",
             "G4ENSDFSTATE": "G4ENSDFSTATEDATA", "G4SAIDDATA": "G4SAIDXSDATA", "G4NDL": "G4NEUTRONHPDATA",
             "RadioactiveDecay": "G4RADIOACTIVEDATA", "G4INCL": "G4INCLDATA", "G4ABLA": "G4ABLADATA",
             "G4PII": "G4PIIDATA", "RealSurface": "G4REALSURFACEDATA"}
    for d in sorted(data.iterdir()) if data.is_dir() else []:
        for prefix, var in names.items():
            if d.is_dir() and d.name.startswith(prefix):
                env[var] = str(d)
    return env


def measure(workload: str, variant: str, cpu: int) -> dict:
    exe = ROOT / f"build/sim/{variant}"
    with tempfile.TemporaryDirectory(dir=ROOT / "build") as tmp:
        cwd = Path(tmp)
        if workload == "b4_full":
            cmds = [[str(exe / "exampleB4a"), "-m", str(SIM / f"macros/{m}.mac")] for m in ("b4_timing_base", "b4_timing")]
            calls = EVENT_COUNTS[1] - EVENT_COUNTS[0]
        else:
            cmds = [[str(exe / "raybox_micro"), "time", str(RAYS), str(n)] for n in REPEATS]
            calls = (REPEATS[1] - REPEATS[0]) * (sum(1 for _ in RAYS.open()) - 1)
        low, high = (perf(c, cpu, cwd) for c in cmds)
        row = {"calls": calls, "ghz": high["ghz"], "stdout_tail": high["stdout_tail"], "low": low, "high": high}
        for k in EVENTS + ["duration_ns"]:
            row[k] = None if None in (low[k], high[k]) else high[k] - low[k]
            row[f"{k}:running_pct"] = min(x.get(f"{k}:running_pct") or 100.0 for x in (low, high))
        if workload == "b4_full":
            row["scoring_csv"] = (cwd / "B4_nt_B4.csv").read_text()
        return row


def cv(values: list[float]) -> float:
    return statistics.stdev(values) / statistics.mean(values)


def quality(rounds: list[dict], limits: dict, before: dict, after: dict, sibling_busy: float) -> dict:
    reasons = [f"incomplete counter: {e}" for e in EVENTS if any(r[e] is None for r in rounds)]
    result = {"sibling_busy": sibling_busy}
    if not reasons:
        for m in limits["metrics"]:
            result[f"cv_{m}"] = cv([r[m] for r in rounds])
            if result[f"cv_{m}"] > limits["max_cv"]:
                reasons.append(f"CV of {m} is {result[f'cv_{m}']:.1%}")
        ghz = [r["ghz"] for r in rounds]
        result["ghz_median"], result["frequency_drop"] = statistics.median(ghz), 1 - min(ghz) / max(ghz)
        if result["frequency_drop"] > limits["max_frequency_drop"]:
            reasons.append(f"frequency dropped by {result['frequency_drop']:.1%}")
    if before["governor"] != "performance" or after["governor"] != "performance":
        reasons.append(f"governor was {before['governor']}, then {after['governor']}")
    if sibling_busy > limits["max_sibling_busy"]:
        reasons.append(f"SMT sibling was {sibling_busy:.0%} busy")
    return {**result, "quarantine_reason": "; ".join(reasons) or None}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workload", choices=["b4_full", "raybox_micro"])
    ap.add_argument("--rounds", type=int, default=7)
    ap.add_argument("--warmup", type=int, default=1)
    ap.add_argument("--cpu", type=int, default=10)
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()

    limits = json.loads((ROOT / "pipeline/lakehouse/thresholds.json").read_text())
    before = host(a.cpu)
    p_cores = Path("/sys/devices/cpu_core/cpus")
    if p_cores.exists():
        lo, hi = (int(x) for x in read(p_cores).split("-"))
        if not lo <= a.cpu <= hi:
            sys.exit(f"CPU {a.cpu} is not a P-core ({lo}-{hi})")
    if not a.smoke:
        problems = []
        if before["perf_event_paranoid"] > 1:
            problems.append("perf_event_paranoid is above 1: sudo sysctl kernel.perf_event_paranoid=1")
        if before["governor"] != "performance":
            problems.append("governor is not performance: sudo cpupower frequency-set -g performance")
        if before["max_khz"] >= before["hardware_max_khz"]:
            problems.append("clock is not capped, so turbo varies between rounds: sudo cpupower frequency-set -u 4.0GHz")
        if limits["status"] != "locked":
            problems.append("thresholds.json is not locked")
        if sh("git", "status", "--porcelain"):
            problems.append("uncommitted changes: a recorded run must match a commit")
        if problems:
            sys.exit("Not ready for a recorded sweep:\n  " + "\n  ".join(problems))
    binary = "exampleB4a" if a.workload == "b4_full" else "raybox_micro"
    digests = {v: sha256(ROOT / f"build/sim/{v}/{binary}") for v in VARIANTS}
    libraries = {v: libraries_sha256(v) for v in VARIANTS}

    rounds = {v: [] for v in VARIANTS}
    sibling, busy, total = before["smt_sibling"], 0, 0
    for n in range(-a.warmup, a.rounds):
        for v in VARIANTS:
            b0, t0 = cpu_ticks(sibling) if sibling is not None else (0, 0)
            row = measure(a.workload, v, a.cpu)
            b1, t1 = cpu_ticks(sibling) if sibling is not None else (0, 1)
            print(f"{'warm-up' if n < 0 else f'round {n}'}  {v:13} {row['duration_ns'] / 1e9:7.3f} s  {row['ghz']:.2f} GHz", flush=True)
            if n >= 0:
                busy, total = busy + b1 - b0, total + t1 - t0
                rounds[v].append({"round": n, **row})
    after = host(a.cpu)

    base = ROOT / ("build/smoke" if a.smoke else "lakehouse/bronze")
    sweep_id, now = str(uuid.uuid4()), datetime.datetime.now(datetime.timezone.utc).isoformat()
    for v in VARIANTS:
        run_id = str(uuid.uuid4())
        manifest = {
            "run_id": run_id, "git_sha": sh("git", "rev-parse", "HEAD"), "versions_lock_hash": sha256(ROOT / "versions.lock"),
            "binary_sha256": digests[v], "ingested_at": now, "variant_id": v, "workload": a.workload, "proof_status": "none",
        }
        q = quality(rounds[v], limits["noise"], before, after, busy / total if total else 0.0)
        out = base / f"perf_pmu/run_id={run_id}"
        out.mkdir(parents=True)
        scoring = [r.pop("scoring_csv", None) for r in rounds[v]]
        if scoring[0]:
            if any(s != scoring[0] for s in scoring):
                q["quarantine_reason"] = "; ".join(filter(None, [q["quarantine_reason"], "scoring differs between rounds"]))
            sc = base / f"geant4_scoring/run_id={run_id}"
            sc.mkdir(parents=True)
            (sc / "events.csv").write_text(scoring[0])
            (sc / "run_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
            (sc / "run_info.json").write_text(json.dumps({"purpose": "timing", "macro": "b4_timing.mac", "libraries_sha256": libraries[v]}) + "\n")
        (out / "perf.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rounds[v]))
        (out / "host.json").write_text(json.dumps({"sweep_id": sweep_id, "libraries_sha256": libraries[v], "before": before, "after": after}, indent=2) + "\n")
        (out / "quality.json").write_text(json.dumps(q, indent=2) + "\n")
        (out / "run_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        med = {k: statistics.median(r[k] for r in rounds[v]) for k in ("duration_ns", "cycles", "instructions")}
        unit, what = rounds[v][0]["calls"], "event" if a.workload == "b4_full" else "call"
        print(f"{v:13} {med['duration_ns'] / unit:12.2f} ns/{what}  {med['cycles'] / unit:12.2f} cycles/{what}  "
              f"IPC {med['instructions'] / med['cycles']:.2f}  {'QUARANTINED: ' + q['quarantine_reason'] if q['quarantine_reason'] else 'ok'}")


if __name__ == "__main__":
    main()
