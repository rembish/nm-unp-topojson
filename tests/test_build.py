"""Tests for src/build.py — orchestrator and write_geojson."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.build import build_features, write_geojson


def test_build_features_direct(base_dest, subunits_gdf, units_gdf, admin1_gdf, disputed_gdf) -> None:
    """build_features builds a direct-strategy destination."""
    # Patch get_destinations to return a single dest
    from unittest.mock import patch

    with patch("src.build.get_destinations", return_value=[base_dest]):
        built = build_features(subunits_gdf, units_gdf, admin1_gdf, disputed_gdf)

    assert 1 in built
    feat = built[1]
    assert feat["properties"]["unp_index"] == 1


def test_build_features_group_remainder_ordering(
    subunits_gdf, units_gdf, admin1_gdf, disputed_gdf
) -> None:
    """build_features processes group_remainder after direct features."""
    import geopandas as gpd
    from shapely.geometry import box, mapping
    from unittest.mock import patch

    # Two features: sub-feature (#2 direct admin1) and remainder (#1 group_remainder)
    sub_dest = {
        "unp_index": 2,
        "name": "North Province",
        "region": "Test",
        "iso_a2": None,
        "iso_a3": None,
        "iso_n3": None,
        "sovereign": "Testland",
        "type": "subnational",
        "strategy": "admin1",
        "adm0_a3": "TST",
        "admin1": ["North Province"],
    }
    rem_dest = {
        "unp_index": 1,
        "name": "Testland",
        "region": "Test",
        "iso_a2": "TS",
        "iso_a3": "TST",
        "iso_n3": 999,
        "sovereign": "Testland",
        "type": "country",
        "strategy": "group_remainder",
        "adm0_a3": "TST",
        "subtract_indices": [2],
    }

    with patch("src.build.get_destinations", return_value=[sub_dest, rem_dest]):
        built = build_features(subunits_gdf, units_gdf, admin1_gdf, disputed_gdf)

    assert 1 in built
    assert 2 in built


def test_build_features_unknown_strategy(
    subunits_gdf, units_gdf, admin1_gdf, disputed_gdf
) -> None:
    """build_features skips features with unknown strategy."""
    dest = {
        "unp_index": 99,
        "name": "Unknown",
        "region": "Test",
        "iso_a2": None,
        "iso_a3": None,
        "iso_n3": None,
        "sovereign": "Test",
        "type": "country",
        "strategy": "totally_unknown",
    }
    from unittest.mock import patch

    with patch("src.build.get_destinations", return_value=[dest]):
        built = build_features(subunits_gdf, units_gdf, admin1_gdf, disputed_gdf)

    assert 99 not in built


def test_write_geojson(tmp_path: Path) -> None:
    """write_geojson writes a valid GeoJSON FeatureCollection."""
    from shapely.geometry import box, mapping

    features = {
        1: {
            "type": "Feature",
            "geometry": mapping(box(0, 0, 1, 1)),
            "properties": {"unp_index": 1, "name": "A"},
        },
        2: {
            "type": "Feature",
            "geometry": mapping(box(1, 0, 2, 1)),
            "properties": {"unp_index": 2, "name": "B"},
        },
    }

    out = tmp_path / "test.geojson"
    write_geojson(features, out)

    assert out.exists()
    with out.open() as f:
        data = json.load(f)
    assert data["type"] == "FeatureCollection"
    assert len(data["features"]) == 2
    # Features should be sorted by unp_index
    assert data["features"][0]["properties"]["unp_index"] == 1
    assert data["features"][1]["properties"]["unp_index"] == 2


def test_write_geojson_creates_parent_dirs(tmp_path: Path) -> None:
    """write_geojson creates parent directories if they don't exist."""
    from shapely.geometry import box, mapping

    features = {
        1: {
            "type": "Feature",
            "geometry": mapping(box(0, 0, 1, 1)),
            "properties": {"unp_index": 1},
        }
    }
    nested = tmp_path / "deep" / "nested" / "out.geojson"
    write_geojson(features, nested)
    assert nested.exists()
