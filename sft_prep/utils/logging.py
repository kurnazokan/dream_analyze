from __future__ import annotations

import logging
import os


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    handler = logging.StreamHandler()
    fmt = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    handler.setFormatter(logging.Formatter(fmt))

    level = os.environ.get("LOG_LEVEL", "INFO").upper()
    logger.setLevel(level)
    logger.addHandler(handler)
    logger.propagate = False
    return logger

