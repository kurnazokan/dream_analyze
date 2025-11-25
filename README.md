## Turkish Dream Interpretation SFT Dataset Optimization

This project transforms a MongoDB-exported Turkish dream interpretation dataset into high-quality Supervised Fine-Tuning (SFT) training files for OpenAI and Cohere.

### Features
- Robust loader for JSON/JSONL
- HTML/SEO noise removal and text normalization
- Field selection from heterogeneous MongoDB records
- Length filtering and duplicate/near-duplicate removal
- Target formatters for OpenAI (chat messages) and Cohere (input/output)
- Output validators and a quality report (before/after stats)

### Quickstart
1) Install dependencies:

pip install -r requirements.txt


2) Run the converter:

run script:
python sft_prep/main.py --input /path/to/dreams_500.json --output-dir /path/to/output/

example :
python3 -m sft_prep/main.py --input /Users/okan/Downloads/dreams_500.json --output-dir /Users/okan/Desktop/demioren/output


3) Outputs:
- openai_train.jsonl
- cohere_train.jsonl
- quality_report.json

### CLI Options
- --min-len (default 20): Minimum char length for both dream and interpretation
- --max-len (default 2000): Maximum char length
- --near-dup-threshold (default 95): RapidFuzz token set ratio for near-duplicates (fallback to fingerprint-only if RapidFuzz not installed)

### OpenAI Format
Each line is a JSON object with chat 'messages' including 'system', 'user', and 'assistant' roles to preserve cultural context and target responses.

### Cohere Format
Each line contains 'input_text' and 'output_text' strings.

### Quality Report
Includes counts, skipped reasons, and length stats for pre/final datasets, plus file paths of outputs.

### Notes
- The pipeline is optimized for ~500 records and runs under a minute on a typical laptop.
- The field selector tries common keys like 'dream', 'interpretation', 'yorum', 'tabir', 'content', etc.

