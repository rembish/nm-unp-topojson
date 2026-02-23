"""Tests for src/category_c.py — disputed, island_bbox, group_remainder, point."""

from __future__ import annotations

import pytest
from shapely.geometry import box, mapping

from src.category_c import (
    extract_disputed,
    extract_group_remainder,
    extract_island_bbox,
    generate_point,
)


# ---------------------------------------------------------------------------
# extract_disputed
# ---------------------------------------------------------------------------


def test_extract_disputed_found(disputed_dest, disputed_gdf) -> None:
    """extract_disputed returns a feature when the name matches."""
    feat = extract_disputed(disputed_dest, disputed_gdf)
    assert feat is not None
    assert feat["properties"]["unp_index"] == 5
    assert feat["properties"]["type"] == "disputed"


def test_extract_disputed_not_found(disputed_dest, disputed_gdf) -> None:
    """extract_disputed returns None when the name is not in the layer."""
    disputed_dest["ne_name"] = "Nonexistent Republic"
    feat = extract_disputed(disputed_dest, disputed_gdf)
    assert feat is None


def test_extract_disputed_fallback_to_name(disputed_gdf) -> None:
    """extract_disputed falls back to dest['name'] when ne_name is absent."""
    dest = {
        "unp_index": 6,
        "name": "Disputed Zone",
        "region": "Test",
        "iso_a2": None,
        "iso_a3": None,
        "iso_n3": None,
        "sovereign": "Testland",
        "type": "disputed",
        "strategy": "disputed",
        # no ne_name — should fall back to name
    }
    feat = extract_disputed(dest, disputed_gdf)
    assert feat is not None


def test_extract_disputed_brk_name_match(disputed_dest) -> None:
    """extract_disputed searches BRK_NAME field."""
    import geopandas as gpd

    gdf = gpd.GeoDataFrame(
        {"NAME": ["Other"], "BRK_NAME": ["Disputed Zone"], "NAME_LONG": [""], "ADMIN": [""]},
        geometry=[box(12, 12, 14, 14)],
        crs="EPSG:4326",
    )
    feat = extract_disputed(disputed_dest, gdf)
    assert feat is not None


# ---------------------------------------------------------------------------
# extract_island_bbox
# ---------------------------------------------------------------------------


def test_extract_island_bbox_found(island_dest, subunits_gdf, units_gdf) -> None:
    """extract_island_bbox extracts islands within the bbox."""
    feat = extract_island_bbox(island_dest, subunits_gdf, units_gdf)
    assert feat is not None
    assert feat["properties"]["unp_index"] == 3


def test_extract_island_bbox_no_match(island_dest, subunits_gdf, units_gdf) -> None:
    """extract_island_bbox returns None when no polygons fall in the bbox."""
    island_dest["bbox"] = (90.0, 90.0, 91.0, 91.0)  # far from test geometry
    feat = extract_island_bbox(island_dest, subunits_gdf, units_gdf)
    assert feat is None


def test_extract_island_bbox_unknown_parent(island_dest, subunits_gdf, units_gdf) -> None:
    """extract_island_bbox returns None for an unknown parent_adm0_a3."""
    island_dest["parent_adm0_a3"] = "ZZZ"
    feat = extract_island_bbox(island_dest, subunits_gdf, units_gdf)
    assert feat is None


def test_extract_island_bbox_no_bbox(island_dest, subunits_gdf, units_gdf) -> None:
    """extract_island_bbox returns None when bbox is missing."""
    del island_dest["bbox"]
    feat = extract_island_bbox(island_dest, subunits_gdf, units_gdf)
    assert feat is None


def test_extract_island_bbox_no_parent(island_dest, subunits_gdf, units_gdf) -> None:
    """extract_island_bbox returns None when parent_adm0_a3 is missing."""
    del island_dest["parent_adm0_a3"]
    feat = extract_island_bbox(island_dest, subunits_gdf, units_gdf)
    assert feat is None


# ---------------------------------------------------------------------------
# extract_group_remainder
# ---------------------------------------------------------------------------


def test_extract_group_remainder_no_subtracts(base_dest, subunits_gdf, units_gdf) -> None:
    """extract_group_remainder returns full country when no subtract_indices."""
    feat = extract_group_remainder(base_dest, subunits_gdf, units_gdf, {})
    assert feat is not None


def test_extract_group_remainder_with_subtract(subunits_gdf, units_gdf) -> None:
    """extract_group_remainder subtracts the built features from the country."""
    import geopandas as gpd
    from shapely.geometry import mapping

    # Create a larger parent geometry
    parent_gdf = gpd.GeoDataFrame(
        {"SU_A3": ["PAR"], "ADM0_A3": ["PAR"], "GU_A3": ["PAR"], "ISO_A3": ["PAR"],
         "NAME": ["Parent"]},
        geometry=[box(0, 0, 10, 10)],
        crs="EPSG:4326",
    )

    dest = {
        "unp_index": 99,
        "name": "Parent Remainder",
        "region": "Test",
        "iso_a2": None,
        "iso_a3": None,
        "iso_n3": None,
        "sovereign": "Parent",
        "type": "country",
        "strategy": "group_remainder",
        "adm0_a3": "PAR",
        "subtract_indices": [101],
    }

    # Built feature covering NW quadrant of parent
    built = {
        101: {
            "type": "Feature",
            "geometry": mapping(box(0, 5, 5, 10)),
            "properties": {},
        }
    }

    feat = extract_group_remainder(dest, parent_gdf, parent_gdf, built)
    assert feat is not None
    from shapely.geometry import shape

    geom = shape(feat["geometry"])
    # Remainder should be smaller than full box(0,0,10,10)
    assert geom.area < box(0, 0, 10, 10).area


def test_extract_group_remainder_no_adm0(base_dest, subunits_gdf, units_gdf) -> None:
    """extract_group_remainder returns None when adm0_a3 is missing."""
    del base_dest["adm0_a3"]
    feat = extract_group_remainder(base_dest, subunits_gdf, units_gdf, {})
    assert feat is None


def test_extract_group_remainder_unknown_adm0(base_dest, subunits_gdf, units_gdf) -> None:
    """extract_group_remainder returns None for unknown adm0_a3."""
    base_dest["adm0_a3"] = "ZZZ"
    feat = extract_group_remainder(base_dest, subunits_gdf, units_gdf, {})
    assert feat is None


# ---------------------------------------------------------------------------
# generate_point
# ---------------------------------------------------------------------------


def test_generate_point_basic(base_dest) -> None:
    """generate_point returns a GeoJSON Point feature."""
    base_dest["lat"] = -25.07
    base_dest["lon"] = -130.09
    feat = generate_point(base_dest)
    assert feat is not None
    assert feat["geometry"]["type"] == "Point"
    coords = feat["geometry"]["coordinates"]
    assert coords[0] == pytest.approx(-130.09)
    assert coords[1] == pytest.approx(-25.07)


def test_generate_point_no_coords(base_dest) -> None:
    """generate_point returns None when lat/lon are missing."""
    feat = generate_point(base_dest)
    assert feat is None


def test_generate_point_properties(base_dest) -> None:
    """generate_point sets all standard UNP properties."""
    base_dest["lat"] = 10.0
    base_dest["lon"] = 20.0
    feat = generate_point(base_dest)
    assert feat is not None
    props = feat["properties"]
    assert props["unp_index"] == 1
    assert props["name"] == "Testland"
    assert props["sovereign"] == "Testland"
