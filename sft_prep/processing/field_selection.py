from __future__ import annotations

from typing import Any, Dict, Optional, Tuple


POSSIBLE_DREAM_FIELDS = [
    "dream",
    "dream_text",
    "ruga_text",
    "content",
    "text",
    "description",
    "body",
    "icerik",
    "metin",
    "ruya",
    "title",
]

POSSIBLE_INTERPRETATION_FIELDS = [
    "interpretation",
    "meaning",
    "comment",
    "tabir",
    "yorum",
    "aciklama",
    "analysis",
    "yazi",
    "text",
    "content",
    "body",
]

POSSIBLE_TAG_FIELDS = [
    "tags",
    "topics",
    "contenttags",
    "texttags",
    "labels",
    "categories",
    "etiketler",
    "symbols",
    "semboller",
]


def _lower_key_map(record: Dict[str, Any]) -> Dict[str, Any]:
    return {str(k).lower(): v for k, v in record.items()}


def _pick_first(record: Dict[str, Any], field_names: list[str]) -> Tuple[Optional[str], Optional[str]]:
    lower_map = _lower_key_map(record)
    for name in field_names:
        key = name.lower()
        if key not in lower_map:
            continue
        val = lower_map.get(key)
        if isinstance(val, str) and val.strip():
            return val, key
        if isinstance(val, list) and val:
            if all(isinstance(v, str) for v in val):
                return ", ".join([v for v in val if isinstance(v, str)]), key
        if isinstance(val, dict):
            text = val.get("text") or val.get("content")
            if isinstance(text, str) and text.strip():
                return text, key
    return None, None


def _collect_tags(record: Dict[str, Any]) -> list[str]:
    tags: list[str] = []
    lower_map = _lower_key_map(record)
    for name in POSSIBLE_TAG_FIELDS:
        val = lower_map.get(name)
        if isinstance(val, list):
            tags.extend([str(x) for x in val])
        elif isinstance(val, str) and val.strip():
            tags.extend([t.strip() for t in val.split(",") if t.strip()])
    seen = set()
    unique = []
    for t in tags:
        if t not in seen:
            unique.append(t)
            seen.add(t)
    return unique


def select_fields(record: Dict[str, Any]) -> Tuple[Optional[str], Optional[str], Dict[str, Any]]:
    dream_val, dream_key = _pick_first(record, POSSIBLE_DREAM_FIELDS)
    interp_val, _ = _pick_first(record, POSSIBLE_INTERPRETATION_FIELDS)
    tags = _collect_tags(record)

    metadata: Dict[str, Any] = {}
    if tags:
        metadata["tags"] = tags
    if record.get("_id"):
        metadata["id"] = str(record.get("_id"))

    title = None
    if "title" in _lower_key_map(record):
        t = _lower_key_map(record).get("title")
        if isinstance(t, str):
            title = t
            metadata["title"] = t

    dream_text = dream_val
    if dream_text and dream_key in {"title", "description"} and len(dream_text) < 40:
        dream_text = f"{dream_text} hakkında bir rüya gördüm. Ne anlama gelir?"

    return dream_text, interp_val, metadata

