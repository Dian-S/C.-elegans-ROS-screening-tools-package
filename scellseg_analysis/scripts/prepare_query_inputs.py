#!/usr/bin/env python3
"""Create a Scellseg query manifest or materialize query input files."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import pandas as pd


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata", required=True, type=Path)
    parser.add_argument("--dataset-root", required=True, type=Path)
    parser.add_argument("--output-root", required=True, type=Path)
    parser.add_argument("--sheet", default="images")
    parser.add_argument(
        "--mode", choices=("manifest", "copy", "symlink"), default="manifest"
    )
    parser.add_argument("--manifest-out", type=Path)
    parser.add_argument("--overwrite", action="store_true")
    return parser.parse_args()


def select_query_rows(metadata: pd.DataFrame) -> pd.DataFrame:
    required = {
        "image_id", "relative_path", "file_format", "fluorescence_type",
        "plate_id", "well_id",
    }
    missing = sorted(required.difference(metadata.columns))
    if missing:
        raise ValueError("Missing metadata columns: " + ", ".join(missing))

    paths = metadata["relative_path"].fillna("").astype(str)
    selected = metadata[
        metadata["file_format"].fillna("").str.lower().eq("tif")
        & paths.str.contains("/raw_data/", regex=False)
        & ~paths.str.contains("/single_worm_data_7.8/", regex=False)
        & paths.str.contains(r"_w1(?:_|\.)", regex=True)
        & metadata["plate_id"].notna()
        & metadata["well_id"].notna()
    ].copy()
    plate_number = selected["plate_id"].astype(str).str.extract(r"(\d+)", expand=False)
    if plate_number.isna().any():
        bad = sorted(selected.loc[plate_number.isna(), "plate_id"].astype(str).unique())
        raise ValueError("Cannot extract plate number from: " + ", ".join(bad))
    selected["plate_number"] = plate_number.astype(int)
    return selected.sort_values(["plate_number", "well_id", "relative_path"])


def materialize(source: Path, destination: Path, mode: str, overwrite: bool) -> str:
    if not source.is_file():
        return "missing_source"
    if mode == "manifest":
        return "source_found"
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() or destination.is_symlink():
        if not overwrite:
            return "destination_exists"
        destination.unlink()
    if mode == "copy":
        shutil.copy2(source, destination)
    else:
        destination.symlink_to(source.resolve())
    return mode + "ed"


def main() -> None:
    args = parse_args()
    metadata = pd.read_excel(args.metadata, sheet_name=args.sheet)
    selected = select_query_rows(metadata)
    records = []

    for row in selected.itertuples(index=False):
        source = args.dataset_root / str(row.relative_path)
        destination = (
            args.output_root
            / ("query-%d" % row.plate_number)
            / (source.stem + "_img.tif")
        )
        records.append({
            "image_id": row.image_id,
            "plate_id": row.plate_id,
            "well_id": row.well_id,
            "source_path": str(source),
            "query_path": str(destination),
            "status": materialize(source, destination, args.mode, args.overwrite),
        })

    manifest = pd.DataFrame.from_records(records)
    manifest_out = args.manifest_out or args.output_root / "query_manifest.csv"
    manifest_out.parent.mkdir(parents=True, exist_ok=True)
    manifest.to_csv(manifest_out, index=False)
    print("Selected %d query images" % len(manifest))
    print("Manifest: %s" % manifest_out)
    if not manifest.empty:
        print(manifest["status"].value_counts(dropna=False).to_string())


if __name__ == "__main__":
    main()
