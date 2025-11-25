import argparse
import os
import sys
from typing import List, Dict, Any, Tuple

try:
    import orjson as json_lib  # type: ignore
    def dumps(obj: Any) -> str:
        return json_lib.dumps(obj).decode("utf-8")
except Exception:  # pragma: no cover
    import json as json_lib  # fallback
    def dumps(obj: Any) -> str:
        return json_lib.dumps(obj, ensure_ascii=False)

from sft_prep.io.loader import load_records
from sft_prep.cleaning.text_cleaning import clean_text
from sft_prep.processing.field_selection import select_fields
from sft_prep.processing.dedup_balance import (
    deduplicate_pairs,
    filter_by_length,
)
from sft_prep.formatters.openai_formatter import to_openai_example
from sft_prep.formatters.cohere_formatter import to_cohere_example
from sft_prep.quality.report import compute_quality_report
from sft_prep.validation.validate import validate_openai_jsonl, validate_cohere_jsonl
from sft_prep.utils.logging import get_logger


logger = get_logger(__name__)


def write_jsonl(path: str, rows: List[Dict[str, Any]]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(dumps(row) + "\n")


def build_examples(records: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    prepared: List[Dict[str, Any]] = []
    skipped_reasons = {"missing_dream": 0, "missing_interpretation": 0}

    for rec in records:
        dream_raw, interp_raw, metadata = select_fields(rec)

        if not dream_raw:
            skipped_reasons["missing_dream"] += 1
            continue
        if not interp_raw:
            skipped_reasons["missing_interpretation"] += 1
            continue

        dream_clean = clean_text(dream_raw)
        interp_clean = clean_text(interp_raw)

        if not dream_clean or not interp_clean:
            # overly aggressive cleaners may empty strings; skip such rows
            skipped_reasons.setdefault("emptied_by_cleaning", 0)
            skipped_reasons["emptied_by_cleaning"] += 1
            continue

        prepared.append(
            {
                "dream": dream_clean,
                "interpretation": interp_clean,
                "metadata": metadata or {},
            }
        )

    return prepared, skipped_reasons


def main() -> None:
    parser = argparse.ArgumentParser(description="Turkish Dream Interpretation SFT Dataset Optimizer")
    parser.add_argument("--input", required=True, help="Path to dreams_500.json or .jsonl")
    parser.add_argument("--output-dir", required=True, help="Directory to write outputs")
    parser.add_argument("--min-len", type=int, default=20, help="Minimum character length for texts")
    parser.add_argument("--max-len", type=int, default=2000, help="Maximum character length for texts")
    parser.add_argument(
        "--near-dup-threshold",
        type=int,
        default=95,
        help="Near-duplicate similarity threshold (0-100). If RapidFuzz unavailable, uses fingerprint dedup only.",
    )

    args = parser.parse_args()

    input_path = os.path.abspath(args.input)
    output_dir = os.path.abspath(args.output_dir)
    os.makedirs(output_dir, exist_ok=True)

    logger.info("Loading records from %s", input_path)
    records = load_records(input_path)
    logger.info("Loaded %d records", len(records))

    logger.info("Preparing examples (cleaning + field selection)")
    prepared, skipped = build_examples(records)
    logger.info("Prepared %d examples (skipped=%s)", len(prepared), skipped)

    logger.info("Filtering by length and deduplicating")
    filtered = filter_by_length(prepared, min_len=args.min_len, max_len=args.max_len)
    deduped = deduplicate_pairs(filtered, similarity_threshold=args.near_dup_threshold)
    logger.info("Filtered %d -> Deduplicated %d", len(filtered), len(deduped))

    logger.info("Formatting for OpenAI and Cohere")
    openai_rows = [to_openai_example(p["dream"], p["interpretation"], p.get("metadata", {})) for p in deduped]
    cohere_rows = [to_cohere_example(p["dream"], p["interpretation"], p.get("metadata", {})) for p in deduped]

    openai_path = os.path.join(output_dir, "openai_train.jsonl")
    cohere_path = os.path.join(output_dir, "cohere_train.jsonl")
    report_path = os.path.join(output_dir, "quality_report.json")

    logger.info("Writing outputs")
    write_jsonl(openai_path, openai_rows)
    write_jsonl(cohere_path, cohere_rows)

    logger.info("Validating outputs")
    validate_openai_jsonl(openai_path)
    validate_cohere_jsonl(cohere_path)

    logger.info("Computing quality report")
    report = compute_quality_report(
        original_records=records,
        prepared_examples=prepared,
        final_examples=deduped,
        skipped=skipped,
        openai_path=openai_path,
        cohere_path=cohere_path,
    )

    with open(report_path, "w", encoding="utf-8") as f:
        f.write(dumps(report))

    logger.info("Done. Outputs written to %s", output_dir)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # pragma: no cover
        logger.exception("Unhandled error: %s", exc)
        sys.exit(1)

