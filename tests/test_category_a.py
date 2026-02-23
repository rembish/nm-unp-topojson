"""Tests for src/category_a.py — direct and subunit extraction."""

from __future__ import annotations

import pytest

from src.category_a import extract_direct, extract_subunit


def test_extract_direct_by_adm0_a3(base_dest, subunits_gdf, units_gdf) -> None:
    """extract_direct finds a feature by adm0_a3 code."""
    feat = extract_direct(base_dest, subunits_gdf, units_gdf)
    assert feat is not None
    assert feat["type"] == "Feature"
    assert feat["properties"]["unp_index"] == 1
    assert feat["properties"]["name"] == "Testland"


def test_extract_direct_by_iso_a3_fallback(subunits_gdf, units_gdf) -> None:
    """extract_direct falls back to iso_a3 when no adm0_a3 provided."""
    dest = {
        "unp_index": 1,
        "name": "Testland",
        "region": "Test Region",
        "iso_a2": "TS",
        "iso_a3": "TST",
        "iso_n3": 999,
        "sovereign": "Testland",
        "type": "country",
        "strategy": "direct",
        # no adm0_a3
    }
    feat = extract_direct(dest, subunits_gdf, units_gdf)
    assert feat is not None


def test_extract_direct_not_found(base_dest, subunits_gdf, units_gdf) -> None:
    """extract_direct returns None for an unknown A3 code."""
    base_dest["adm0_a3"] = "ZZZ"
    base_dest["iso_a3"] = "ZZZ"
    base_dest["name"] = "Nowhere"
    feat = extract_direct(base_dest, subunits_gdf, units_gdf)
    assert feat is None


def test_extract_direct_name_fallback(units_gdf, subunits_gdf) -> None:
    """extract_direct falls back to NAME match when A3 lookup fails."""
    dest = {
        "unp_index": 1,
        "name": "Testland",
        "region": "Test Region",
        "iso_a2": "TS",
        "iso_a3": None,
        "iso_n3": None,
        "sovereign": "Testland",
        "type": "country",
        "strategy": "direct",
        "adm0_a3": "ZZZ",  # wrong code, should fall back to name
    }
    feat = extract_direct(dest, subunits_gdf, units_gdf)
    assert feat is not None
    assert feat["properties"]["name"] == "Testland"


def test_extract_direct_properties(base_dest, subunits_gdf, units_gdf) -> None:
    """extract_direct sets all standard UNP properties correctly."""
    feat = extract_direct(base_dest, subunits_gdf, units_gdf)
    assert feat is not None
    props = feat["properties"]
    assert props["unp_index"] == 1
    assert props["region"] == "Test Region"
    assert props["iso_a2"] == "TS"
    assert props["iso_a3"] == "TST"
    assert props["iso_n3"] == 999
    assert props["sovereign"] == "Testland"
    assert props["type"] == "country"


def test_extract_subunit_by_su_a3(subunit_dest, subunits_gdf) -> None:
    """extract_subunit finds a feature by SU_A3 code."""
    feat = extract_subunit(subunit_dest, subunits_gdf)
    assert feat is not None
    assert feat["type"] == "Feature"
    assert feat["properties"]["unp_index"] == 4


def test_extract_subunit_not_found(subunit_dest, subunits_gdf) -> None:
    """extract_subunit returns None for an unknown SU_A3 code."""
    subunit_dest["su_a3"] = "ZZZ"
    subunit_dest["name"] = "Nowhere"
    feat = extract_subunit(subunit_dest, subunits_gdf)
    assert feat is None


def test_extract_subunit_no_su_a3(base_dest, subunits_gdf) -> None:
    """extract_subunit returns None when su_a3 is not in dest."""
    feat = extract_subunit(base_dest, subunits_gdf)
    assert feat is None


def test_extract_direct_with_merge_a3(base_dest, subunits_gdf, units_gdf) -> None:
    """extract_direct merges additional features listed in merge_a3."""
    # merge_a3 with a non-existent code — should still return main geometry
    base_dest["merge_a3"] = ["ZZZ"]
    feat = extract_direct(base_dest, subunits_gdf, units_gdf)
    assert feat is not None
