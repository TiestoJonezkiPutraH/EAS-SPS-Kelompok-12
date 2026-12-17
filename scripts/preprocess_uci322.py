#!/usr/bin/env python3
"""
Preprocess UCI 322: Gas Sensor Array Under Dynamic Gas Mixtures.

The source archive contains two whitespace-delimited TXT files. This script
streams each file line by line, validates its 19 numeric fields, and writes
manageable CSV parts for subsequent Rust processing.

Example:
    python scripts/preprocess_uci322.py \
        --input "gas+sensor+array+under+dynamic+gas+mixtures.zip" \
        --output data/uci322_preprocessed \
        --chunk-rows 100000
"""

import argparse
import csv
import json
import zipfile
from pathlib import Path

FILES = (
    ("ethylene_CO.txt", "CO"),
    ("ethylene_methane.txt", "Methane"),
)


def preprocess_one(archive, filename, gas_name, output_dir, chunk_rows):
    folder = output_dir / Path(filename).stem
    folder.mkdir(parents=True, exist_ok=True)

    columns = (
        ["time_seconds", f"{gas_name.lower()}_conc_ppm", "ethylene_conc_ppm"]
        + [f"sensor_{i:02d}" for i in range(1, 17)]
    )

    part_number = 0
    rows_in = 0
    rows_valid = 0
    rows_invalid = 0
    rows_in_part = 0
    output_file = None
    writer = None

    try:
        with archive.open(filename) as source:
            # The first line is a descriptive header, not a data record.
            source.readline()

            for line_number, raw_line in enumerate(source, start=2):
                rows_in += 1
                try:
                    values = raw_line.decode("ascii").split()
                    if len(values) != 19:
                        raise ValueError("expected exactly 19 fields")
                    # Validate every field before writing the row.
                    for value in values:
                        float(value)
                except (UnicodeDecodeError, ValueError):
                    rows_invalid += 1
                    continue

                if writer is None or rows_in_part >= chunk_rows:
                    if output_file is not None:
                        output_file.close()
                    part_number += 1
                    rows_in_part = 0
                    part_path = folder / (
                        f"{Path(filename).stem}_part_{part_number:03d}.csv"
                    )
                    output_file = part_path.open(
                        "w", newline="", encoding="utf-8"
                    )
                    writer = csv.writer(output_file)
                    writer.writerow(columns)

                writer.writerow(values)
                rows_in_part += 1
                rows_valid += 1
    finally:
        if output_file is not None:
            output_file.close()

    return {
        "source_file": filename,
        "rows_read": rows_in,
        "valid_rows_written": rows_valid,
        "invalid_rows_skipped": rows_invalid,
        "csv_parts": part_number,
        "columns": columns,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Clean and split UCI 322 gas sensor TXT files into CSV parts."
    )
    parser.add_argument("--input", required=True, help="Path to the source ZIP archive.")
    parser.add_argument(
        "--output",
        default="data/uci322_preprocessed",
        help="Output directory (default: data/uci322_preprocessed).",
    )
    parser.add_argument(
        "--chunk-rows",
        type=int,
        default=100000,
        help="Maximum data rows per CSV part (default: 100000).",
    )
    args = parser.parse_args()

    if args.chunk_rows < 1:
        parser.error("--chunk-rows must be at least 1")

    input_path = Path(args.input)
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    results = []
    with zipfile.ZipFile(input_path, "r") as archive:
        available = set(archive.namelist())
        missing = [name for name, _ in FILES if name not in available]
        if missing:
            parser.error(
                "The ZIP archive is missing required files: " + ", ".join(missing)
            )

        for filename, gas_name in FILES:
            print(f"Processing {filename} ...", flush=True)
            result = preprocess_one(
                archive, filename, gas_name, output_dir, args.chunk_rows
            )
            results.append(result)
            print(
                f"  valid={result['valid_rows_written']:,}; "
                f"invalid={result['invalid_rows_skipped']:,}; "
                f"parts={result['csv_parts']}",
                flush=True,
            )

    manifest = {
        "dataset": "UCI 322 - Gas Sensor Array Under Dynamic Gas Mixtures",
        "input_archive": str(input_path),
        "chunk_rows": args.chunk_rows,
        "processing": [
            "Skip the descriptive first line of each source TXT file.",
            "Parse 19 whitespace-separated fields per data row.",
            "Validate that all 19 fields are numeric.",
            "Skip malformed, missing, or non-numeric rows.",
            "Keep valid rows in their original order and preserve all measurements.",
            "Do not apply outlier removal, normalization, filtering, or resampling.",
        ],
        "files": results,
    }
    manifest_path = output_dir / "preprocessing_manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    print(f"Done. Manifest: {manifest_path}", flush=True)


if __name__ == "__main__":
    main()
