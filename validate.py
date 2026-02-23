"""Validation script for NM-UNP TopoJSON output."""

from __future__ import annotations

import json
import sys
from pathlib import Path

OUTPUT_DIR = Path(__file__).resolve().parent / "output"

REQUIRED_PROPS = ["unp_index", "name", "region", "sovereign", "type"]
TOTAL_REGIONS = 264


def _valid_indices() -> set[int]:
    """Return the set of valid unp_index values from regions.csv."""
    import csv

    regions_csv = Path(__file__).resolve().parent / "regions.csv"
    with regions_csv.open(newline="", encoding="utf-8") as f:
        return {int(row["unp_index"]) for row in csv.DictReader(f)}


def validate_geojson(path: Path) -> bool:
    """Validate the merged GeoJSON file.

    Checks:
    - Exactly 264 features present.
    - All unp_index values are unique and match regions.csv.
    - All required properties are non-null on every feature.
    - Every feature has a geometry.

    Args:
        path: Path to the ``merged.geojson`` file to validate.

    Returns:
        ``True`` if all checks pass, ``False`` otherwise.
    """
    print(f"Validating {path}...")

    with path.open() as f:
        data = json.load(f)

    features = data.get("features", [])
    print(f"  Features: {len(features)}")

    if len(features) != TOTAL_REGIONS:
        print(f"  ERROR: Expected {TOTAL_REGIONS} features, got {len(features)}")

    indices: set[int] = set()
    errors: list[str] = []
    for feat in features:
        props = feat.get("properties", {})
        idx = props.get("unp_index")

        if idx is None:
            errors.append(f"Feature missing unp_index: {props.get('name', '???')}")
            continue

        if idx in indices:
            errors.append(f"Duplicate unp_index: {idx}")
        indices.add(idx)

        for prop in REQUIRED_PROPS:
            if props.get(prop) is None:
                errors.append(f"[{idx}] {props.get('name', '???')}: missing '{prop}'")

        geom = feat.get("geometry")
        if geom is None:
            errors.append(f"[{idx}] {props.get('name', '???')}: missing geometry")

    expected = _valid_indices()
    missing = sorted(expected - indices)
    extra = sorted(indices - expected)

    if missing:
        print(
            f"  Missing indices ({len(missing)}): {missing[:20]}"
            f"{'...' if len(missing) > 20 else ''}"
        )
    if extra:
        print(f"  Extra indices: {extra}")

    for err in errors[:20]:
        print(f"  ERROR: {err}")
    if len(errors) > 20:
        print(f"  ... and {len(errors) - 20} more errors")

    size_kb = path.stat().st_size / 1024
    print(f"  File size: {size_kb:.0f} KB")

    print(f"\n  Summary: {len(features)} features, {len(missing)} missing, {len(errors)} errors")
    return len(errors) == 0 and len(missing) == 0


def validate_topojson(path: Path) -> bool:
    """Validate the final TopoJSON file.

    Checks:
    - Total geometry count across all objects equals 264.
    - File size is within the 600 KB target (warns if exceeded).

    Args:
        path: Path to the ``unp-265.json`` TopoJSON file to validate.

    Returns:
        ``True`` if the geometry count is exactly 264, ``False`` otherwise.
    """
    print(f"\nValidating {path}...")

    with path.open() as f:
        data = json.load(f)

    objects = data.get("objects", {})
    total_features = 0
    for name, obj in objects.items():
        geoms = obj.get("geometries", [])
        total_features += len(geoms)
        print(f"  Object '{name}': {len(geoms)} geometries")

    print(f"  Total features: {total_features}")

    size_kb = path.stat().st_size / 1024
    print(f"  File size: {size_kb:.0f} KB")

    if size_kb > 600:
        print("  WARNING: File exceeds 600 KB target")

    return total_features == TOTAL_REGIONS


def main() -> None:
    """Validate both merged.geojson and unp-265.json if present.

    Exits with code 1 if any check fails, code 0 if all pass.
    """
    ok = True

    geojson_path = OUTPUT_DIR / "merged.geojson"
    if geojson_path.exists():
        if not validate_geojson(geojson_path):
            ok = False
    else:
        print(f"GeoJSON not found: {geojson_path}")
        ok = False

    topojson_path = OUTPUT_DIR / "unp-265.json"
    if topojson_path.exists():
        if not validate_topojson(topojson_path):
            ok = False
    else:
        print(f"TopoJSON not found: {topojson_path}")

    if not ok:
        print("\nValidation FAILED")
        sys.exit(1)
    else:
        print("\nValidation PASSED")


if __name__ == "__main__":
    main()
