"""UNP destination definitions — 265 regions loaded from regions.csv."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .types import UnpDestination

REGIONS_CSV = Path(__file__).resolve().parent.parent / "regions.csv"


def get_destinations() -> list[UnpDestination]:
    """Return all 265 UNP destinations as dicts with extraction config.

    Reads ``regions.csv`` from the project root and parses each row into a
    destination config dict.  Strategy-specific columns (adm0_a3, su_a3,
    admin1_names, bbox, etc.) are only included in the dict when non-empty.

    Returns:
        List of 265 destination config dicts, one per UNP region, sorted by
        ``unp_index``.
    """
    results: list[UnpDestination] = []

    with REGIONS_CSV.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            d: dict[str, Any] = {
                "unp_index": int(row["unp_index"]),
                "name": row["name"],
                "region": row["region"],
                "iso_a2": row["iso_a2"] or None,
                "iso_a3": row["iso_a3"] or None,
                "iso_n3": int(row["iso_n3"]) if row["iso_n3"] else None,
                "sovereign": row["sovereign"],
                "type": row["type"],
                "strategy": row["strategy"] or "direct",
            }

            # Strategy-specific fields — only added when present in CSV
            if row.get("adm0_a3"):
                d["adm0_a3"] = row["adm0_a3"]
            if row.get("su_a3"):
                d["su_a3"] = row["su_a3"]
            if row.get("admin1_names"):
                d["admin1"] = [n.strip() for n in row["admin1_names"].split(";") if n.strip()]
            if row.get("parent_adm0_a3"):
                d["parent_adm0_a3"] = row["parent_adm0_a3"]
            if row.get("bbox"):
                parts = [float(x) for x in row["bbox"].split(",")]
                d["bbox"] = tuple(parts)  # (west, south, east, north)
            if row.get("point_lat"):
                d["lat"] = float(row["point_lat"])
            if row.get("point_lon"):
                d["lon"] = float(row["point_lon"])
            if row.get("subtract_indices"):
                d["subtract_indices"] = [
                    int(i.strip()) for i in row["subtract_indices"].split(";") if i.strip()
                ]
            if row.get("disputed_name"):
                # ne_name is used by extract_disputed to look up in the NE layer
                d["ne_name"] = row["disputed_name"]
            if row.get("merge_a3"):
                d["merge_a3"] = [c.strip() for c in row["merge_a3"].split(";") if c.strip()]
            if row.get("merge_disputed"):
                d["merge_disputed"] = [
                    n.strip() for n in row["merge_disputed"].split(";") if n.strip()
                ]
            if row.get("subtract_disputed"):
                d["subtract_disputed"] = [
                    n.strip() for n in row["subtract_disputed"].split(";") if n.strip()
                ]

            results.append(d)

    return results
