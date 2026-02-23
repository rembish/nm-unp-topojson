"""Tests for src/category_b.py — admin1 extraction."""

from __future__ import annotations

import pytest

from src.category_b import extract_admin1


def test_extract_admin1_basic(admin1_dest, admin1_gdf) -> None:
    """extract_admin1 returns a feature for a matching province."""
    feat = extract_admin1(admin1_dest, admin1_gdf)
    assert feat is not None
    assert feat["type"] == "Feature"
    assert feat["properties"]["unp_index"] == 2


def test_extract_admin1_no_match(admin1_dest, admin1_gdf) -> None:
    """extract_admin1 returns None when province name is not found."""
    admin1_dest["admin1"] = ["Nonexistent Province"]
    feat = extract_admin1(admin1_dest, admin1_gdf)
    assert feat is None


def test_extract_admin1_no_adm0_a3(admin1_dest, admin1_gdf) -> None:
    """extract_admin1 returns None when adm0_a3 is missing."""
    del admin1_dest["adm0_a3"]
    feat = extract_admin1(admin1_dest, admin1_gdf)
    assert feat is None


def test_extract_admin1_no_names(admin1_dest, admin1_gdf) -> None:
    """extract_admin1 returns None when admin1 list is empty."""
    admin1_dest["admin1"] = []
    feat = extract_admin1(admin1_dest, admin1_gdf)
    assert feat is None


def test_extract_admin1_multiple_provinces(admin1_gdf) -> None:
    """extract_admin1 dissolves multiple matching provinces."""
    dest = {
        "unp_index": 10,
        "name": "Both Provinces",
        "region": "Test Region",
        "iso_a2": None,
        "iso_a3": None,
        "iso_n3": None,
        "sovereign": "Testland",
        "type": "subnational",
        "strategy": "admin1",
        "adm0_a3": "TST",
        "admin1": ["North Province", "South Province"],
    }
    feat = extract_admin1(dest, admin1_gdf)
    assert feat is not None
    # Dissolved geometry should cover the whole country box
    from shapely.geometry import shape

    geom = shape(feat["geometry"])
    assert geom.area > 0


def test_extract_admin1_properties(admin1_dest, admin1_gdf) -> None:
    """extract_admin1 sets all standard UNP properties."""
    feat = extract_admin1(admin1_dest, admin1_gdf)
    assert feat is not None
    props = feat["properties"]
    assert props["unp_index"] == 2
    assert props["type"] == "subnational"
    assert props["sovereign"] == "Testland"


def test_extract_admin1_unknown_adm0(admin1_dest, admin1_gdf) -> None:
    """extract_admin1 returns None for an unknown country code."""
    admin1_dest["adm0_a3"] = "ZZZ"
    feat = extract_admin1(admin1_dest, admin1_gdf)
    assert feat is None
