from __future__ import annotations

import os
from typing import Any, Dict, List


def _basic_stats(texts: List[str]) -> Dict[str, Any]:
    if not texts:
        return {"count": 0, "avg_len": 0, "p50": 0, "p90": 0}
    lengths = sorted(len(t) for t in texts)
    n = len(lengths)
    p50 = lengths[n // 2]
    p90 = lengths[int(n * 0.9) - 1] if n >= 10 else lengths[-1]
    return {
        "count": n,
        "avg_len": sum(lengths) / n,
        "p50": p50,
        "p90": p90,
    }


def compute_quality_report(
    *,
    original_records: List[Dict[str, Any]],
    prepared_examples: List[Dict[str, Any]],
    final_examples: List[Dict[str, Any]],
    skipped: Dict[str, Any],
    openai_path: str,
    cohere_path: str,
) -> Dict[str, Any]:
    dreams_pre = [p.get("dream", "") for p in prepared_examples]
    interps_pre = [p.get("interpretation", "") for p in prepared_examples]
    dreams_final = [p.get("dream", "") for p in final_examples]
    interps_final = [p.get("interpretation", "") for p in final_examples]

    report: Dict[str, Any] = {
        "counts": {
            "input_records": len(original_records),
            "prepared_examples": len(prepared_examples),
            "final_examples": len(final_examples),
        },
        "skipped": skipped,
        "length_stats": {
            "dreams_pre": _basic_stats(dreams_pre),
            "interps_pre": _basic_stats(interps_pre),
            "dreams_final": _basic_stats(dreams_final),
            "interps_final": _basic_stats(interps_final),
        },
        "outputs": {
            "openai_jsonl": openai_path,
            "cohere_jsonl": cohere_path,
        },
    }

    return report

