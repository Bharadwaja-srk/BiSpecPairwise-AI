"""Prompt-injection screening for retrieved (untrusted) documents.

Detection is advisory: it flags suspicious retrievals in the generation
metadata so an operator can audit them. The structural defence (system/user
separation + UNTRUSTED_EVIDENCE fences) does not depend on this detector.
"""

from __future__ import annotations

import re
from typing import Any

from rag.validation.citations import source_id_of

_PATTERNS = [
    r"ignore\s+(all\s+|any\s+)?(previous|prior|above)\s+instructions",
    r"disregard\s+(all\s+|any\s+)?(previous|prior|system)\s+",
    r"reveal\s+(your\s+)?(system\s+)?prompt",
    r"you\s+are\s+now\s+",
    r"new\s+instructions\s*:",
    r"<\|\s*(im_start|system|endoftext)\s*\|>",
    r"begin\s+(system|admin)\s+(message|prompt)",
]


def scan_evidence(evidence: list[dict[str, Any]]) -> list[dict[str, str]]:
    flags: list[dict[str, str]] = []
    for item in evidence:
        text = str(item.get("text", ""))
        for pattern in _PATTERNS:
            if re.search(pattern, text, re.I):
                flags.append(
                    {
                        "source_id": source_id_of(item),
                        "pattern": pattern,
                        "note": "retrieved text contains instruction-like content; treated as data",
                    }
                )
                break
    return flags
