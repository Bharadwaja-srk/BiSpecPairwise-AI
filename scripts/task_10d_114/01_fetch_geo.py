"""Task 10D.114 step 1: fetch official GEO sample metadata for GSE131907.

Fetches the 58 GSM brief SOFT records (GSM3827114..GSM3827171) from NCBI GEO,
stores the raw text for provenance, and parses the fields needed to verify the
sample -> patient mapping. No values are inferred; every patient ID comes from
the official `patient id:` sample characteristic.

Usage: python scripts/task_10d_114/01_fetch_geo.py
"""
from __future__ import annotations

import csv
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "processed" / "experiments" / "NSCLC_task_10d_114"
RAW = OUT / "geo_raw"
GSM_START = 3827114
GSM_END = 3827171
URL = "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={gsm}&targ=self&form=text&view=brief"
FIELDS = ("patient id", "tumor stage", "tissue origin abbrevation", "tissue origin abbreviation")


def fetch(gsm: str, attempts: int = 3) -> str:
    last: Exception | None = None
    for i in range(attempts):
        try:
            req = urllib.request.Request(URL.format(gsm=gsm), headers={"User-Agent": "BiSpecPairwise-task-10d-114/1.0"})
            with urllib.request.urlopen(req, timeout=45) as r:
                return r.read().decode("utf-8", "replace")
        except (urllib.error.URLError, TimeoutError) as exc:  # pragma: no cover - network dependent
            last = exc
            time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"failed to fetch {gsm}: {last}")


def parse(gsm: str, text: str) -> dict[str, str]:
    rec = {"gsm": gsm}
    for line in text.splitlines():
        if not line.startswith("!Sample_"):
            continue
        if " = " not in line:
            continue
        key, value = line.split(" = ", 1)
        key = key[len("!Sample_"):].strip()
        value = value.strip()
        if key == "title":
            rec["sample_title"] = value
        elif key == "geo_accession":
            rec["geo_accession"] = value
        elif key == "source_name_ch1":
            rec["source_name"] = value
        elif key == "characteristics_ch1":
            if ": " in value:
                ck, cv = value.split(": ", 1)
                ck = ck.strip().lower()
                if ck == "patient id":
                    rec["patient_id"] = cv.strip()
                elif ck == "tumor stage":
                    rec["tumor_stage"] = cv.strip()
                elif ck in ("tissue origin abbrevation", "tissue origin abbreviation"):
                    rec["tissue_origin_geo"] = cv.strip()
    return rec


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    retrieved = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows: list[dict[str, str]] = []
    for n in range(GSM_START, GSM_END + 1):
        gsm = f"GSM{n}"
        text = fetch(gsm)
        (RAW / f"{gsm}.txt").write_text(text, encoding="utf-8")
        rec = parse(gsm, text)
        rec["retrieved_utc"] = retrieved
        rec["evidence_url"] = URL.format(gsm=gsm)
        rows.append(rec)
        print(f"{gsm} {rec.get('sample_title','?'):<14} patient={rec.get('patient_id','?'):<6} "
              f"origin={rec.get('tissue_origin_geo','?'):<7} stage={rec.get('tumor_stage','?')}")
        time.sleep(0.4)

    cols = ["gsm", "sample_title", "patient_id", "tissue_origin_geo", "tumor_stage",
            "source_name", "retrieved_utc", "evidence_url"]
    csv_path = OUT / "geo_gsm_metadata.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    patients = {r.get("patient_id") for r in rows}
    titles = {r.get("sample_title") for r in rows}
    print(f"\nrows={len(rows)} unique_gsm={len({r['gsm'] for r in rows})} "
          f"unique_titles={len(titles)} unique_patients={len(patients)}")
    with csv_path.open("r", encoding="utf-8") as fh:
        missing = [r[0] for r in csv.reader(fh) if any(not c for c in r)]
    if missing:
        print(f"WARNING: incomplete rows detected: {missing}")
    print(f"wrote {csv_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
