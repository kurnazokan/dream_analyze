from __future__ import annotations

import html
import re
from typing import Optional

try:
    from bs4 import BeautifulSoup
except Exception:
    BeautifulSoup = None


URL_RE = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
EMAIL_RE = re.compile(r"\b[\w.%+-]+@[\w.-]+\.[A-Za-z]{2,}\b")
WHITESPACE_RE = re.compile(r"\s+")
MULTI_PUNCT_RE = re.compile(r"([!?,.;:]){2,}")
EMOJI_RE = re.compile(
    "[\U0001F600-\U0001F64F]|"
    "[\U0001F300-\U0001F5FF]|"
    "[\U0001F680-\U0001F6FF]|"
    "[\U0001F1E0-\U0001F1FF]",
    flags=re.UNICODE,
)


def strip_html(text: str) -> str:
    if not text:
        return ""
    if BeautifulSoup is not None:
        try:
            soup = BeautifulSoup(text, "lxml")
            return soup.get_text(separator=" ")
        except Exception:
            pass
    
    text = html.unescape(text)
    text = re.sub(r"<[^>]+>", " ", text)
    return text


def normalize_whitespace(text: str) -> str:
    text = WHITESPACE_RE.sub(" ", text)
    return text.strip()


def remove_noise(text: str) -> str:
    text = URL_RE.sub(" ", text)
    text = EMAIL_RE.sub(" ", text)
    text = EMOJI_RE.sub(" ", text)
    text = MULTI_PUNCT_RE.sub(lambda m: m.group(1), text)
    return text


def clean_text(text: Optional[str]) -> str:
    if not text:
        return ""
    text = strip_html(text)
    text = remove_noise(text)
    text = normalize_whitespace(text)
    return text

