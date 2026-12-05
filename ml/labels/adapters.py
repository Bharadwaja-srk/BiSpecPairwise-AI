"""Read-only adapters for existing indication-scoped clinical source rows.

Legacy stage/status fields are retained as metadata only. They are never
converted into label_value.
"""
from __future__ import annotations

import csv
import hashlib
import re
from dataclasses import dataclass
from datetime import date
from enum import Enum
from pathlib import Path
from typing import Iterable

from .schema import LabelOrigin, LabelRecord, LabelStatus, ProvenanceStatus, canonical_target_pair


CLINICAL_SOURCE = Path("docs/target_universe/clinical_four_indication_draft_v3.csv")


class AdapterStatus(str, Enum):
    BLOCKED = "BLOCKED"
    PENDING_REVIEW = "PENDING_REVIEW"


@dataclass(frozen=True)
class DatasetLabelAdapterResult:
    dataset_id: str
    indication: str
    status: AdapterStatus
    labels: tuple[LabelRecord, ...]
    issues: tuple[str, ...]


ADAPTERS = {
    "NSCLC": ("GSE131907", "in-scope:NSCLC"),
    "HCC": ("GSE156625", "in-scope:liver-HCC"),
    "PDAC": ("GSE205013", "in-scope:pancreatic"),
    "HNSCC": ("GSE164690", "in-scope:HNSCC"),
}


def _full_date(value: str) -> str | None:
    try:
        parsed = date.fromisoformat(value)
    except (TypeError, ValueError):
        return None
    return parsed.isoformat() if parsed.isoformat() == value else None


def _identifier(text: str) -> str | None:
    match = re.search(r"\bNCT\d{8}\b", text, re.IGNORECASE)
    return match.group(0).upper() if match else None


def _stable_label_id(row: dict[str, str], pair: str, dataset_id: str) -> str:
    identity = "\x1f".join((
        dataset_id,
        row.get("drug", ""),
        row.get("indication", ""),
        pair,
        row.get("source_url", ""),
    ))
    digest = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:16]
    return f"{dataset_id}-CAND-{digest}"


def adapt_dataset_labels(
    indication: str,
    *,
    clinical_path: Path = CLINICAL_SOURCE,
) -> DatasetLabelAdapterResult:
    """Adapt existing source records to pending review objects without labels."""
    key = indication.strip().upper()
    if key not in ADAPTERS:
        raise ValueError(f"unsupported indication adapter: {indication}")
    dataset_id, scope = ADAPTERS[key]
    if not clinical_path.is_file():
        return DatasetLabelAdapterResult(
            dataset_id, key, AdapterStatus.BLOCKED, (),
            (f"clinical source file is unavailable: {clinical_path.as_posix()}",),
        )

    issues: list[str] = []
    labels: list[LabelRecord] = []
    try:
        with clinical_path.open(encoding="utf-8-sig", newline="") as handle:
            rows = [row for row in csv.DictReader(handle) if row.get("indication_scope", "").strip() == scope]
    except (OSError, csv.Error) as exc:
        return DatasetLabelAdapterResult(
            dataset_id, key, AdapterStatus.BLOCKED, (),
            (f"clinical source could not be read: {type(exc).__name__}",),
        )

    for row_number, row in enumerate(rows, start=2):
        try:
            pair = canonical_target_pair(f"{row.get('target1','')}__{row.get('target2','')}")
        except ValueError as exc:
            issues.append(f"row {row_number}: invalid target pair: {exc}")
            continue
        trial_id = _identifier(" ".join((row.get("indication", ""), row.get("source_url", ""))))
        raw_eligibility = row.get("eligible_training", "").strip().lower()
        rejected_by_source = raw_eligibility in {"no", "false", "0"}
        status = LabelStatus.REJECTED if rejected_by_source else LabelStatus.PENDING_REVIEW
        reason = None
        if rejected_by_source:
            reason = (
                "source curation excludes this candidate; this is not a negative clinical label: "
                + (row.get("inclusion_rationale", "").strip() or "reason not supplied")
            )
        source_url = row.get("source_url", "").strip() or None
        labels.append(LabelRecord(
            label_id=_stable_label_id(row, pair, dataset_id),
            target_pair=pair,
            indication=key,
            dataset_id=dataset_id,
            label_value=None,
            label_status=status,
            endpoint_name=None,
            endpoint_definition=None,
            evidence_type=None,
            evidence_source=source_url,
            evidence_identifier=trial_id,
            evidence_date=_full_date(row.get("evidence_date", "").strip()),
            provenance_status=ProvenanceStatus.UNVERIFIED,
            patient_group_id=None,
            study_group_id=trial_id,
            exclusion_reason=reason,
            label_origin=LabelOrigin.CLINICAL_EVIDENCE,
            source_metadata={
                "program": row.get("drug", ""),
                "source_eligibility": row.get("eligible_training", ""),
                "legacy_stage_rank": row.get("stage_rank", ""),
                "legacy_status": row.get("status", ""),
                "evidence_date_raw": row.get("evidence_date", ""),
                "verification_status": row.get("verification_status", ""),
                "interpretation": "candidate source record only; no label value assigned",
            },
        ))
    if not labels:
        issues.append(f"no source label candidates found for {key} in {clinical_path.as_posix()}")
        return DatasetLabelAdapterResult(dataset_id, key, AdapterStatus.BLOCKED, (), tuple(issues))
    issues.append("endpoint and label policy are not scientifically approved; candidates remain unlabelled")
    return DatasetLabelAdapterResult(
        dataset_id, key, AdapterStatus.PENDING_REVIEW, tuple(labels), tuple(issues)
    )


def adapt_all_datasets(
    *, clinical_path: Path = CLINICAL_SOURCE
) -> tuple[DatasetLabelAdapterResult, ...]:
    return tuple(adapt_dataset_labels(name, clinical_path=clinical_path) for name in ADAPTERS)
