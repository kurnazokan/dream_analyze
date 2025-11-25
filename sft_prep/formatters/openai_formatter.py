from __future__ import annotations

from typing import Any, Dict, List


SYSTEM_PROMPT = (
    "Yanıtlarda Türk rüya tabiri geleneğine uygun, saygılı, dengeli ve açıklayıcı bir üslup kullan. "
    "Sembolleri kültürel bağlamda açıkla, kanıtlanmamış iddialardan kaçın ve kişisel yargılardan uzak dur."
)


def to_openai_example(dream: str, interpretation: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
    user_lines: List[str] = [f"Rüyam: {dream}"]
    tags = metadata.get("tags")
    if tags:
        user_lines.append("Bağlam: " + ", ".join(map(str, tags)))
    user_content = "\n".join(user_lines)

    return {
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
            {"role": "assistant", "content": interpretation},
        ]
    }

