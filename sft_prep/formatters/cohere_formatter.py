from __future__ import annotations

from typing import Any, Dict, List


def to_cohere_example(dream: str, interpretation: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
    parts: List[str] = [f"Rüyam: {dream}"]
    tags = metadata.get("tags")
    if tags:
        parts.append("Bağlam: " + ", ".join(map(str, tags)))
    input_text = "\n".join(parts)

    return {
        "input_text": input_text,
        "output_text": interpretation,
    }

