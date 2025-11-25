from __future__ import annotations

import json
from typing import Any, Dict


def _read_jsonl(path: str):
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def validate_openai_jsonl(path: str) -> None:
    allowed_roles = {"system", "user", "assistant"}
    count = 0
    for obj in _read_jsonl(path):
        count += 1
        if "messages" not in obj or not isinstance(obj["messages"], list):
            raise ValueError(f"OpenAI row {count} missing messages list")
        roles = [m.get("role") for m in obj["messages"]]
        if not all(r in allowed_roles for r in roles):
            raise ValueError(f"OpenAI row {count} has invalid role")
        # must include assistant target
        if not any(m.get("role") == "assistant" for m in obj["messages"]):
            raise ValueError(f"OpenAI row {count} missing assistant message")


def validate_cohere_jsonl(path: str) -> None:
    count = 0
    for obj in _read_jsonl(path):
        count += 1
        if "input_text" not in obj or "output_text" not in obj:
            raise ValueError(f"Cohere row {count} missing input_text/output_text")
        if not isinstance(obj["input_text"], str) or not isinstance(obj["output_text"], str):
            raise ValueError(f"Cohere row {count} fields must be strings")

