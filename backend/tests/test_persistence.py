"""Persistence helpers: non-finite floats must never reach JSONB columns."""

from __future__ import annotations

import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "backend"))


def test_json_safe_replaces_nan_and_inf():
    from app.services.persistence import _json_safe

    cleaned = _json_safe(
        {
            "nan": float("nan"),
            "inf": float("inf"),
            "nested": [float("-inf"), {"x": float("nan")}],
            "ok": 0.5,
            "text": "x",
        }
    )
    assert cleaned["nan"] is None
    assert cleaned["inf"] is None
    assert cleaned["nested"] == [None, {"x": None}]
    assert cleaned["ok"] == 0.5
    assert cleaned["text"] == "x"
    assert not math.isnan(cleaned["ok"])
