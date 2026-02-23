"""Tests for src/destinations.py — CSV-based region loader."""

from __future__ import annotations

import csv
import io
from pathlib import Path
from unittest.mock import patch

import pytest

from src.destinations import get_destinations


def test_get_destinations_returns_264() -> None:
    """get_destinations returns exactly 264 entries (Crimea merged into Ukraine)."""
    dests = get_destinations()
    assert len(dests) == 264


def test_all_indices_present() -> None:
    """All unp_index values are unique and no duplicates; 58 (Crimea) removed."""
    dests = get_destinations()
    indices = [d["unp_index"] for d in dests]
    assert len(indices) == len(set(indices)), "Duplicate indices found"
    assert 58 not in indices, "Crimea (#58) should have been removed"
    assert 265 in indices, "Last index 265 should still be present"


def test_required_fields_present() -> None:
    """Every destination has all required base fields."""
    required = {"unp_index", "name", "region", "sovereign", "type", "strategy"}
    for d in get_destinations():
        missing = required - set(d.keys())
        assert not missing, f"[{d.get('unp_index')}] missing fields: {missing}"


def test_types_are_valid() -> None:
    """All type values are one of the allowed literals."""
    valid_types = {"country", "territory", "disputed", "subnational", "antarctic"}
    for d in get_destinations():
        assert d["type"] in valid_types, f"[{d['unp_index']}] invalid type: {d['type']!r}"


def test_strategies_are_valid() -> None:
    """All strategy values are one of the known strategies."""
    valid = {"direct", "subunit", "admin1", "group_remainder", "disputed", "island_bbox", "point"}
    for d in get_destinations():
        assert d["strategy"] in valid, (
            f"[{d['unp_index']}] invalid strategy: {d['strategy']!r}"
        )


def test_iso_n3_is_int_or_none() -> None:
    """iso_n3 is always an int or None, never a string."""
    for d in get_destinations():
        v = d.get("iso_n3")
        assert v is None or isinstance(v, int), (
            f"[{d['unp_index']}] iso_n3 is {type(v)}: {v!r}"
        )


def test_admin1_strategy_has_admin1_list() -> None:
    """Every admin1-strategy destination has a non-empty 'admin1' list."""
    for d in get_destinations():
        if d["strategy"] == "admin1":
            names = d.get("admin1", [])
            assert names, f"[{d['unp_index']}] admin1 strategy but no admin1 list"
            assert all(isinstance(n, str) for n in names)


def test_island_bbox_strategy_has_bbox() -> None:
    """Every island_bbox-strategy destination has a 4-element bbox tuple."""
    for d in get_destinations():
        if d["strategy"] == "island_bbox":
            bbox = d.get("bbox")
            assert bbox is not None, f"[{d['unp_index']}] island_bbox has no bbox"
            assert len(bbox) == 4, f"[{d['unp_index']}] bbox has {len(bbox)} elements"
            assert all(isinstance(x, float) for x in bbox)


def test_point_strategy_has_coords() -> None:
    """Every point-strategy destination has lat and lon."""
    for d in get_destinations():
        if d["strategy"] == "point":
            assert "lat" in d, f"[{d['unp_index']}] point strategy has no lat"
            assert "lon" in d, f"[{d['unp_index']}] point strategy has no lon"
            assert isinstance(d["lat"], float)
            assert isinstance(d["lon"], float)


def test_group_remainder_has_subtract_indices() -> None:
    """Every group_remainder destination has a non-empty subtract_indices list."""
    for d in get_destinations():
        if d["strategy"] == "group_remainder":
            si = d.get("subtract_indices", [])
            assert si, f"[{d['unp_index']}] group_remainder has no subtract_indices"
            assert all(isinstance(i, int) for i in si)


def test_disputed_strategy_has_ne_name() -> None:
    """Every disputed-strategy destination has ne_name for NE layer lookup."""
    for d in get_destinations():
        if d["strategy"] == "disputed":
            assert "ne_name" in d, f"[{d['unp_index']}] disputed strategy has no ne_name"


def test_direct_strategy_has_adm0_a3() -> None:
    """Most direct-strategy destinations have adm0_a3."""
    for d in get_destinations():
        if d["strategy"] == "direct":
            # adm0_a3 or at least iso_a3 must exist for lookup
            has_code = bool(d.get("adm0_a3") or d.get("iso_a3"))
            assert has_code, f"[{d['unp_index']}] direct strategy has no lookup code"


def test_subunit_strategy_has_su_a3() -> None:
    """Every subunit-strategy destination has su_a3."""
    for d in get_destinations():
        if d["strategy"] == "subunit":
            assert "su_a3" in d, f"[{d['unp_index']}] subunit strategy has no su_a3"


def test_specific_entries() -> None:
    """Spot-check a few known destinations."""
    dests = {d["unp_index"]: d for d in get_destinations()}

    # Afghanistan (#2) — direct, has ISO codes
    afg = dests[2]
    assert afg["name"] == "Afghanistan"
    assert afg["strategy"] == "direct"
    assert afg["iso_a3"] == "AFG"
    assert afg["iso_n3"] == 4

    # Russia (#193) — group_remainder subtracting republics
    russia = dests[193]
    assert russia["strategy"] == "group_remainder"
    assert 47 in russia["subtract_indices"]
    assert 64 in russia["subtract_indices"]

    # Pitcairn (#185) — point strategy
    pitcairn = dests[185]
    assert pitcairn["strategy"] == "point"
    assert pitcairn["lat"] == pytest.approx(-25.07)
    assert pitcairn["lon"] == pytest.approx(-130.09)

    # England (#73) — subunit
    england = dests[73]
    assert england["strategy"] == "subunit"
    assert england["su_a3"] == "ENG"

    # Ascension (#15) — island_bbox
    ascension = dests[15]
    assert ascension["strategy"] == "island_bbox"
    assert ascension["parent_adm0_a3"] == "SHN"
    assert len(ascension["bbox"]) == 4


def test_csv_file_exists() -> None:
    """regions.csv exists in the project root."""
    csv_path = Path(__file__).resolve().parent.parent / "regions.csv"
    assert csv_path.exists(), "regions.csv not found in project root"


def test_csv_has_correct_header() -> None:
    """regions.csv has the expected column headers."""
    csv_path = Path(__file__).resolve().parent.parent / "regions.csv"
    with csv_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []

    required_cols = {
        "unp_index", "name", "region", "type", "sovereign",
        "strategy", "adm0_a3", "su_a3", "admin1_names",
        "parent_adm0_a3", "bbox", "point_lat", "point_lon",
        "subtract_indices", "disputed_name",
    }
    missing = required_cols - set(headers)
    assert not missing, f"CSV missing columns: {missing}"


def test_malformed_csv_missing_column(tmp_path: Path) -> None:
    """get_destinations raises an error when iso_n3 is non-numeric."""
    bad_csv = tmp_path / "regions.csv"
    bad_csv.write_text(
        "unp_index,name,region,type,sovereign,iso_a2,iso_a3,iso_n3,"
        "strategy,adm0_a3,su_a3,admin1_names,parent_adm0_a3,bbox,"
        "point_lat,point_lon,subtract_indices,disputed_name\n"
        "1,Test,Europe,country,Test,TS,TST,not-a-number,direct,TST,,,,,,,,\n"
    )
    with patch("src.destinations.REGIONS_CSV", bad_csv):
        with pytest.raises(ValueError):
            get_destinations()
