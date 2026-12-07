"""Run the full Task 10D.114 NSCLC patient-level evidence pipeline.

Steps are deterministic and read-only with respect to source matrices. The only
new files are under data/processed/experiments/NSCLC_task_10d_114/, the crosswalk
deliverable in docs/, and the report.

Usage: python scripts/task_10d_114/run_all.py [--skip-fetch]
"""
from __future__ import annotations

import importlib.metadata as md
import json
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "processed" / "experiments" / "NSCLC_task_10d_114"
LOGS = OUT / "logs"

STEPS = [
    ("00_inspect.py", "structural inspection (stdout only)"),
    ("01_fetch_geo.py", "official GEO GSM metadata fetch"),
    ("02_build_crosswalk.py", "build + validate 58/44 crosswalk"),
    ("03_cluster_composition.py", "sample/patient cluster composition"),
    ("04_patient_sensitivity.py", "leave-one-patient-out + origin exclusion"),
    ("05_marker_feasibility.py", "streamed UMI marker detection feasibility"),
    ("06_summarize_markers.py", "compact marker summaries"),
]

PACKAGES = ["numpy", "pandas", "h5py", "scipy", "anndata", "scanpy"]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    LOGS.mkdir(parents=True, exist_ok=True)
    skip_fetch = "--skip-fetch" in sys.argv
    started = datetime.now(timezone.utc)
    records = []
    for script, purpose in STEPS:
        if skip_fetch and script == "01_fetch_geo.py":
            records.append({"script": script, "skipped": True})
            continue
        t0 = time.time()
        log = LOGS / f"{script.replace('.py', '')}.log"
        print(f"[run] {script} — {purpose}")
        with log.open("w", encoding="utf-8") as fh:
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "task_10d_114" / script)],
                               cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT, text=True)
        records.append({
            "script": script, "purpose": purpose, "returncode": r.returncode,
            "seconds": round(time.time() - t0, 1), "log": str(log.relative_to(ROOT)),
        })
        if r.returncode != 0:
            print(f"[fail] {script} exited {r.returncode}; see {log}")
            break

    manifest = {
        "task": "10D.114",
        "started_utc": started.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "finished_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "python": sys.version,
        "platform": platform.platform(),
        "packages": {p: (md.version(p) if _has(p) else None) for p in PACKAGES},
        "steps": records,
    }
    (OUT / "run_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0 if all(r.get("returncode", 1) == 0 for r in records) else 1


def _has(name: str) -> bool:
    try:
        md.version(name)
        return True
    except md.PackageNotFoundError:
        return False


if __name__ == "__main__":
    raise SystemExit(main())
