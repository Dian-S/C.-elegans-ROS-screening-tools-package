#!/usr/bin/env python3
"""Audit the observed Scellseg directory layout and file counts."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


EXPECTED = {
    "query_tiff": 702,
    "mask_png": 702,
    "preview_png": 702,
    "seg_npy": 702,
    "outline_txt": 702,
    "single_tiff": 4878,
    "output_tiff": 4878,
    "results_table": 8,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--json-out", type=Path)
    return parser.parse_args()


def count_files(directory: Path, pattern: str) -> int:
    return sum(1 for path in directory.glob(pattern) if path.is_file())


def stem_set(directory: Path) -> set[str]:
    return {path.stem for path in directory.glob("*.tif") if path.is_file()}


def main() -> None:
    args = parse_args()
    per_batch = []
    totals = Counter()
    unmatched = {}

    for batch in range(1, 9):
        query = args.root / ("query-%d" % batch)
        single = args.root / ("single-%d" % batch)
        output = args.root / ("output-%d" % batch)
        counts = {
            "batch": batch,
            "query_tiff": count_files(query, "*.tif"),
            "mask_png": count_files(query, "*_cp_masks.png"),
            "preview_png": count_files(query, "*_cp_output.png"),
            "seg_npy": count_files(query, "*_seg.npy"),
            "outline_txt": count_files(query, "*_cp_outlines.txt"),
            "single_tiff": count_files(single, "*.tif"),
            "output_tiff": count_files(output, "*.tif"),
            "results_table": count_files(output, "Results.xls"),
        }
        per_batch.append(counts)
        totals.update({key: value for key, value in counts.items() if key != "batch"})
        single_stems = stem_set(single)
        output_stems = stem_set(output)
        unmatched[str(batch)] = {
            "single_only": sorted(single_stems - output_stems),
            "output_only": sorted(output_stems - single_stems),
        }

    summary = {
        "root": str(args.root),
        "expected": EXPECTED,
        "observed": dict(totals),
        "matches_expected": {
            key: totals[key] == expected for key, expected in EXPECTED.items()
        },
        "per_batch": per_batch,
        "unmatched_instance_filenames": unmatched,
    }
    rendered = json.dumps(summary, indent=2, ensure_ascii=False)
    print(rendered)
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(rendered + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
