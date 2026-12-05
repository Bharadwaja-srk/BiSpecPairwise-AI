"""Conservative, content-based relevance labels for retrieved biomedical sources.

These labels describe topic fit and study type. They do not determine whether a
claim is true or whether its citation/quote passes the independent validator.
"""

from __future__ import annotations

import re
from datetime import date
from typing import Any

Relevance = str
EvidenceType = str
_CLINICAL_PATTERN = r"\b(?:clinical trial|phase\s*(?:IV|III|II|I|[1-4])|NCT\d{8})\b"

_INDICATION_ALIASES: dict[str, tuple[str, ...]] = {
    "HCC": (r"\bHCC\b", r"\bhepatocellular carcinoma\b"),
    "HNSCC": (r"\bHNSCC\b", r"\bhead[- ]and[- ]neck squamous cell carcinoma\b"),
    "NSCLC": (r"\bNSCLC\b", r"\bnon[- ]small[- ]cell lung (?:cancer|carcinoma)\b"),
    "PDAC": (r"\bPDAC\b", r"\bpancreatic ductal adenocarcinoma\b"),
}

_TARGET_ALIASES: dict[str, tuple[str, ...]] = {
    "CD274": (
        r"\bCD274\b", r"\bPD[- ]?L1\b", r"\bPD[- ]?L1(?=[x×])",
        r"(?<=[x×])PD[- ]?L1\b", r"\bprogrammed death[- ]ligand 1\b", r"\bB7[- ]?H1\b",
    ),
    "CTLA4": (
        r"\bCTLA[- ]?4\b", r"\bCTLA[- ]?4(?=[x×])", r"(?<=[x×])CTLA[- ]?4\b",
        r"\bcytotoxic T[- ]lymphocyte[- ]associated protein 4\b",
    ),
    "PDCD1": (
        r"\bPDCD1\b", r"\bPD[- ]?1\b", r"\bPD[- ]?1(?=[x×])",
        r"(?<=[x×])PD[- ]?1\b", r"\bprogrammed cell death 1\b",
    ),
    "ERBB2": (r"\bERBB2\b", r"\bHER[- ]?2\b"),
    "EGFR": (r"\bEGFR\b", r"\bERBB1\b"),
    "ERBB3": (r"\bERBB3\b", r"\bHER[- ]?3\b"),
    "MSLN": (r"\bMSLN\b", r"\bmesothelin\b"),
    "MUC1": (r"\bMUC1\b", r"\bMUC[- ]?1\b"),
    "CD19": (r"\bCD19\b",),
    "CD20": (r"\bCD20\b",),
    "CD3": (r"\bCD3\b",),
    "BCMA": (r"\bBCMA\b",),
    "DLL3": (r"\bDLL3\b",),
    "NRG1": (r"\bNRG1\b", r"\bneuregulin[- ]1\b"),
}

_PRECLINICAL_PATTERNS: dict[str, tuple[str, ...]] = {
    "in_vitro": (r"\bin vitro\b", r"\bcell[- ]line (?:assay|model|study)\b", r"\bcultured cells?\b"),
    "animal": (r"\b(?:animal|murine|mouse|mice) (?:model|study|experiment|xenograft)\b", r"\bxenograft model\b"),
    "ex_vivo": (r"\bex vivo\b",),
}

_OTHER_CANCER_TERMS = (
    r"\bbreast cancer\b", r"\bcolorectal cancer\b", r"\bmelanoma\b",
    r"\brenal cell carcinoma\b", r"\bgastric cancer\b", r"\besophageal cancer\b",
    r"\bovarian cancer\b", r"\bprostate cancer\b", r"\bsmall[- ]cell lung cancer\b",
)
_OTHER_TARGET_TERMS = tuple(
    pattern for symbol, patterns in _TARGET_ALIASES.items()
    if symbol not in {"CD274", "CTLA4"}
    for pattern in patterns
)


def _matches(text: str, patterns: tuple[str, ...]) -> bool:
    return any(re.search(pattern, text, re.IGNORECASE) for pattern in patterns)


def _spans(text: str, patterns: tuple[str, ...]) -> list[tuple[int, int]]:
    return [match.span() for pattern in patterns for match in re.finditer(pattern, text, re.IGNORECASE)]


def _target_patterns(symbol: str) -> tuple[str, ...]:
    canonical = re.sub(r"[^A-Z0-9]", "", str(symbol or "").upper())
    return _TARGET_ALIASES.get(canonical, (rf"\b{re.escape(str(symbol or '').strip())}\b",))


def _indication_relevance(item: dict[str, Any], cancer_type: str | None) -> Relevance:
    selected = str(cancer_type or "").strip().upper()
    patterns = _INDICATION_ALIASES.get(selected)
    if not patterns:
        return "unclear"
    title = str(item.get("title") or item.get("source_title") or "")
    text = " ".join((title, str(item.get("text") or item.get("snippet") or "")))
    if _matches(title, patterns):
        return "direct"
    if _matches(text, patterns):
        # A selected indication named in a patient/cohort/trial context is
        # direct; a passing mention in a mixed-cancer source is left uncertain.
        if re.search(r"\b(?:patients?|participants?|cohort|trial|study)\b", text, re.IGNORECASE):
            return "direct"
        return "unclear"
    other_indications = [name for name, aliases in _INDICATION_ALIASES.items()
                         if name != selected and _matches(text, aliases)]
    if other_indications or _matches(text, _OTHER_CANCER_TERMS):
        return "indirect"
    return "unclear"


def _registry_pair_evidence(
    item: dict[str, Any],
    target1: str,
    target2: str,
) -> list[dict]:
    """Resolve documented registry interventions to target identities."""
    from rag.retrieval.intervention_identity import (
        resolve_registry_interventions,
    )

    metadata = item.get("metadata")

    if not isinstance(metadata, dict):
        return []

    if metadata.get("retrieval_method") != "clinicaltrials-v2":
        return []

    if _evidence_types(item)[0] != "clinical_trial":
        return []

    interventions = metadata.get("registry_interventions")

    if not isinstance(interventions, list):
        return []

    def canonical(target):
        value = target.strip()

        for gene, patterns in _TARGET_ALIASES.items():
            if any(
                re.fullmatch(pattern, value, re.IGNORECASE)
                for pattern in patterns
            ):
                return gene

        return value.upper()

    requested = {canonical(target1), canonical(target2)}

    if len(requested) != 2:
        return []

    return [
        identity
        for identity in resolve_registry_interventions(interventions)
        if set(identity["targets"]) == requested
    ]


def _target_pair_relevance(
    item: dict[str, Any], target1: str | None, target2: str | None
) -> Relevance:
    if not target1 or not target2:
        return "unclear"
    if _registry_pair_evidence(item, target1, target2):
        return "direct"
    title = str(item.get("title") or item.get("source_title") or "")
    text = " ".join((title, str(item.get("text") or item.get("snippet") or "")))
    first_spans = _spans(text, _target_patterns(target1))
    second_spans = _spans(text, _target_patterns(target2))
    first = bool(first_spans)
    second = bool(second_spans)
    if first_spans and second_spans:
        # Pair relevance requires both targets in one sentence plus evidence
        # that they belong to one named bispecific/dual-target intervention.
        # This prevents independent mentions elsewhere in an article from
        # being mistaken for a tested target pair.
        for sentence in re.split(r"(?<=[.!?])\s+", text):
            a = _spans(sentence, _target_patterns(target1))
            b = _spans(sentence, _target_patterns(target2))
            for a_start, a_end in a:
                for b_start, b_end in b:
                    start, end = min(a_start, b_start), max(a_end, b_end)
                    if end - start > 220:
                        continue
                    between = sentence[min(a_end, b_end):max(a_start, b_start)]
                    local = sentence[max(0, start - 70):min(len(sentence), end + 90)]
                    separator = between.strip().lower()
                    joined_by_symbol = separator in {"/", "+", "×", "x"}
                    joined_by_and = separator == "and"
                    pair_language = bool(re.search(
                        r"\b(?:bispecific|dual(?:[- ]target(?:ed|ing)?)?|co[- ]target(?:ed|ing)?|simultaneous)\b",
                        local,
                        re.IGNORECASE,
                    ))
                    named_intervention = bool(re.search(
                        r"\b(?:KN\d{2,}|AK\d{2,}|MEDI\d{2,})\b",
                        local,
                    ))
                    explicit_targeting = bool(re.search(
                        r"\b(?:anti[- ]|against|target(?:s|ing)?|binds?|blocks?|inhibits?)\b",
                        local,
                        re.IGNORECASE,
                    ))
                    if pair_language and (
                        joined_by_symbol or (joined_by_and and (named_intervention or explicit_targeting))
                    ):
                        return "direct"
        # Co-mention alone is ambiguous. Reserve "indirect" for partial
        # coverage or a source that explicitly discusses another pair.
        if _matches(text, _OTHER_TARGET_TERMS) and re.search(
            r"\b(?:bispecific|dual[- ]target|co[- ]target|targets?|targeting|blocks?|against|signaling)\b|[/+×]",
            text,
            re.IGNORECASE,
        ):
            return "indirect"
        return "unclear"
    if first or second:
        if _evidence_types(item)[0] in {"review", "regulatory"}:
            return "unclear"
        return "indirect"
    if _matches(text, _OTHER_TARGET_TERMS) and re.search(
        r"\b(?:bispecific|dual[- ]target|co[- ]target|targets?|targeting|blocks?|against|signaling)\b|[/+×]",
        text,
        re.IGNORECASE,
    ):
        return "indirect"
    return "unclear"


def _trial_status_metadata(item: dict[str, Any]) -> dict[str, str]:
    """Preserve dated registry status and flag old or undated statuses."""
    if _evidence_types(item)[0] != "clinical_trial":
        return {}
    source = str(item.get("source") or item.get("source_type") or "").lower()
    text = " ".join((
        str(item.get("text") or item.get("snippet") or ""),
        str(item.get("title") or item.get("source_title") or ""),
    ))
    registry_status_present = "trial-registry" in source or bool(re.search(
        r"\b(?:registry|clinicaltrials\.gov)\b.{0,100}\b(?:status|updated|update)\b|"
        r"\bstatus\b.{0,100}\b(?:registry|clinicaltrials\.gov)\b",
        text,
        re.IGNORECASE,
    ))
    if not registry_status_present:
        return {}
    match = re.search(
        r"(?:last\s+)?(?:registry\s+)?(?:update|updated|status\s+as\s+of)\s*[:(]?\s*(20\d{2})(?:[-/](\d{1,2}))?",
        text,
        re.IGNORECASE,
    )
    metadata = item.get("metadata")
    metadata = metadata if isinstance(metadata, dict) else {}

    verified = str(metadata.get("status_verified_date") or "")
    structured = re.fullmatch(
        r"(20\d{2})-(0[1-9]|1[0-2])",
        verified,
    )

    if structured:
        year, month = map(int, structured.groups())
    elif match:
        year = int(match.group(1))
        month = int(match.group(2) or 1)
        month = min(max(month, 1), 12)
    else:
        return {"trial_status_freshness": "unavailable"}

    if (year, month) > (date.today().year, date.today().month):
        return {"trial_status_freshness": "unavailable"}
    as_of = f"{year:04d}-{month:02d}"
    age_months = (date.today().year - year) * 12 + date.today().month - month
    return {
        "trial_status_as_of": as_of,
        "trial_status_freshness": "stale" if age_months >= 12 else "recent",
    }


def _evidence_types(item: dict[str, Any]) -> list[str]:
    title = str(item.get("title") or item.get("source_title") or "")
    text = str(item.get("text") or item.get("snippet") or "")
    source = str(item.get("source") or item.get("source_type") or "").lower()
    metadata = item.get("metadata") if isinstance(item.get("metadata"), dict) else {}
    source_label = " ".join((source, str(metadata.get("publication_type") or ""), title))

    if re.search(r"\b(?:systematic review|meta[- ]analysis|review article|literature review|review|overview)\b", source_label, re.IGNORECASE):
        return ["review"]
    if "trial-registry" in source or re.search(_CLINICAL_PATTERN, source_label, re.IGNORECASE):
        return ["clinical_trial"]
    if source in {"regulatory", "regulatory-news", "sponsor-statement"}:
        return ["regulatory"]

    found = [kind for kind, patterns in _PRECLINICAL_PATTERNS.items() if _matches(title, patterns)]
    if not found:
        # Body text can include background citations to animal or cell work.
        # Require experimental language before using body-only study labels.
        experimental = re.search(r"\b(?:we tested|we evaluated|was tested|were tested|treated cells?|mice received|xenograft model)\b", text, re.IGNORECASE)
        if experimental:
            found = [kind for kind, patterns in _PRECLINICAL_PATTERNS.items() if _matches(text, patterns)]
    if len(found) > 1:
        return ["mixed", *found]
    if found:
        return found
    if re.search(_CLINICAL_PATTERN, text, re.IGNORECASE) \
            and re.search(r"\b(?:patients?|participants?|enrolled|randomi[sz]ed|cohort)\b", text, re.IGNORECASE):
        return ["clinical_trial"]
    return ["other"]


def assess_source_relevance(
    item: dict[str, Any], *, cancer_type: str | None, target1: str | None, target2: str | None
) -> dict[str, Any]:
    """Add separate topical relevance and study-type labels to one source."""
    indication = _indication_relevance(item, cancer_type)
    pair = _target_pair_relevance(item, target1, target2)
    registry_evidence = (
        _registry_pair_evidence(item, target1, target2)
        if target1 and target2 else []
    )
    types = _evidence_types(item)
    if indication == "direct" and pair == "direct":
        directness = "indirect" if types[0] in {"review", "regulatory"} else "direct" if types[0] in {
            "clinical_trial", "in_vitro", "animal", "ex_vivo", "mixed"
        } else "unclear"
    elif "indirect" in {indication, pair}:
        directness = "indirect"
    else:
        directness = "unclear"
    return {
        "indication_relevance": indication,
        "target_pair_relevance": pair,
        **(
            {"intervention_identity_evidence": registry_evidence}
            if registry_evidence else {}
        ),
        "evidence_directness": directness,
        "evidence_scope": directness,  # backwards-compatible alias
        "evidence_type": types[0],
        "evidence_types": types,
        **_trial_status_metadata(item),
    }


def rank_evidence(
    evidence: list[dict[str, Any]], *, cancer_type: str | None, target1: str | None, target2: str | None
) -> list[dict[str, Any]]:
    """Rerank semantic candidates with transparent, bounded relevance bonuses.

    The original cosine `score` is retained unchanged. No candidate is removed
    by a new similarity threshold; all items remain eligible for final top-k.
    """
    ranked: list[tuple[float, float, int, dict[str, Any]]] = []
    for index, raw in enumerate(evidence):
        row = dict(raw)
        labels = assess_source_relevance(
            row, cancer_type=cancer_type, target1=target1, target2=target2
        )
        row.update(labels)
        semantic = float(row.get("score", 0.0) or 0.0)
        bonus = {
            "indication_relevance": {"direct": 0.14, "indirect": -0.06, "unclear": 0.0},
            "target_pair_relevance": {"direct": 0.20, "indirect": -0.03, "unclear": 0.0},
        }
        score = semantic + bonus["indication_relevance"][labels["indication_relevance"]]
        score += bonus["target_pair_relevance"][labels["target_pair_relevance"]]
        if labels["evidence_type"] in {"clinical_trial", "in_vitro", "animal", "ex_vivo", "mixed"}:
            score += 0.025
        elif labels["evidence_type"] == "review":
            score -= 0.02
        row["retrieval_rank_score"] = round(score, 4)
        ranked.append((score, semantic, -index, row))
    ranked.sort(key=lambda entry: entry[:3], reverse=True)
    return [entry[3] for entry in ranked]


def aggregate_claim_relevance(
    claim: dict[str, Any], evidence: list[dict[str, Any]]
) -> dict[str, Any]:
    """Derive claim topic labels from its cited source assessments, not the LLM."""
    by_id = {}

    for item in evidence:
        sid = str(
            item.get("source_id")
            or f"chunk:{item.get('chunk_id') or 'unknown'}"
        )
        by_id.setdefault(sid, []).append(item)

    def normalize(value):
        return " ".join(str(value or "").split()).casefold()

    cited = []

    for sid in dict.fromkeys(map(str, claim.get("source_ids") or [])):
        candidates = by_id.get(sid, [])

        quotes = [
            normalize(q.get("quote"))
            for q in (claim.get("quotes") or [])
            if isinstance(q, dict)
            and str(q.get("source_id")) == sid
            and normalize(q.get("quote"))
        ]

        if quotes:
            matched = [
                item for item in candidates
                if any(
                    quote in normalize(item.get("text"))
                    for quote in quotes
                )
            ]
            cited.extend(matched)
        elif len(candidates) == 1:
            cited.extend(candidates)

    if not cited:
        return {
            "indication_relevance": "unclear",
            "target_pair_relevance": "unclear",
            "evidence_directness": "unclear",
            "evidence_scope": "unclear",
            "evidence_type": "unclear",
            "evidence_types": ["unclear"],
        }

    def merge(key: str) -> str:
        values = {str(item.get(key, "unclear")) for item in cited}
        if "direct" in values:
            return "direct"
        if "indirect" in values:
            return "indirect"
        return "unclear"

    types = sorted({kind for item in cited for kind in item.get("evidence_types", [item.get("evidence_type", "unclear")])})
    if len(types) == 1:
        evidence_type = types[0]
    elif types == ["unclear"]:
        evidence_type = "unclear"
    else:
        evidence_type = "mixed"
    directness = merge("evidence_directness")
    return {
        "indication_relevance": merge("indication_relevance"),
        "target_pair_relevance": merge("target_pair_relevance"),
        "evidence_directness": directness,
        "evidence_scope": directness,
        "evidence_type": evidence_type,
        "evidence_types": types,
    }
