from __future__ import annotations

import re
from typing import Dict, List

try:
    from rapidfuzz import fuzz
except Exception:
    fuzz = None


def _canonicalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"[\-_.:,;!""'`~]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _fingerprint(text: str) -> str:
    tokens = re.findall(r"\w+", _canonicalize(text))
    stop = {
        "ve", "veya", "ile", "ama", "fakat", "ancak", "bir", "bu", "da", "de", "için",
        "çok", "az", "gibi", "mi", "mu", "mı", "mü", "ne", "ki", "ya", "ya da",
    }
    tokens = [t for t in tokens if len(t) > 2 and t not in stop]
    tokens = sorted(set(tokens))
    return " ".join(tokens[:25])


def filter_by_length(pairs: List[Dict], min_len: int, max_len: int) -> List[Dict]:
    result: List[Dict] = []
    for p in pairs:
        d = p.get("dream", "")
        i = p.get("interpretation", "")
        if not (min_len <= len(d) <= max_len):
            continue
        if not (min_len <= len(i) <= max_len):
            continue
        result.append(p)
    return result


def deduplicate_pairs(pairs: List[Dict], similarity_threshold: int = 95) -> List[Dict]:
    seen_hash = set()
    buckets: Dict[str, List[Dict]] = {}
    unique: List[Dict] = []

    for p in pairs:
        dream = p.get("dream", "")
        key = _fingerprint(dream)
        if not key:
            continue
        if key not in buckets:
            buckets[key] = []
        buckets[key].append(p)

    for key, bucket in buckets.items():
        # exact canonical hash dedup
        local_seen = set()
        local_unique: List[Dict] = []
        for p in bucket:
            ch = _canonicalize(p.get("dream", "")) + "|" + _canonicalize(p.get("interpretation", ""))
            if ch in local_seen:
                continue
            local_seen.add(ch)
            local_unique.append(p)

        if fuzz is None:
            for p in local_unique:
                uh = _canonicalize(p.get("dream", ""))
                if uh in seen_hash:
                    continue
                seen_hash.add(uh)
                unique.append(p)
            continue

        kept: List[Dict] = []
        for candidate in local_unique:
            is_dup = False
            for kept_item in kept:
                score = fuzz.token_set_ratio(candidate.get("dream", ""), kept_item.get("dream", ""))
                if score >= similarity_threshold:
                    is_dup = True
                    break
            if not is_dup:
                kept.append(candidate)

        for p in kept:
            uh = _canonicalize(p.get("dream", ""))
            if uh in seen_hash:
                continue
            seen_hash.add(uh)
            unique.append(p)

    return unique

