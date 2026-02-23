"""Tests for src/utils.py — shared GIS utilities."""

from __future__ import annotations

import pytest
from shapely.geometry import MultiPolygon, Point, Polygon, box

from src.utils import (
    dissolve_geometries,
    extract_polygons_by_bbox,
    get_country_geom,
    make_properties,
    to_feature,
)


def test_dissolve_geometries_single() -> None:
    """dissolve_geometries with one geometry returns that geometry."""
    poly = box(0, 0, 1, 1)
    result = dissolve_geometries([poly])
    assert result.area == pytest.approx(1.0)


def test_dissolve_geometries_multiple() -> None:
    """dissolve_geometries merges adjacent polygons."""
    a = box(0, 0, 1, 1)
    b = box(1, 0, 2, 1)
    result = dissolve_geometries([a, b])
    assert result.area == pytest.approx(2.0)


def test_extract_polygons_by_bbox_match() -> None:
    """extract_polygons_by_bbox returns the polygon whose centroid is in bbox."""
    multi = MultiPolygon([box(0, 0, 1, 1), box(10, 10, 11, 11)])
    result = extract_polygons_by_bbox(multi, (9.0, 9.0, 12.0, 12.0))
    assert result is not None
    assert isinstance(result, Polygon)
    assert result.bounds == pytest.approx((10, 10, 11, 11))


def test_extract_polygons_by_bbox_no_match() -> None:
    """extract_polygons_by_bbox returns None when nothing matches."""
    poly = box(0, 0, 1, 1)
    result = extract_polygons_by_bbox(poly, (90.0, 90.0, 91.0, 91.0))
    assert result is None


def test_extract_polygons_by_bbox_single_polygon() -> None:
    """extract_polygons_by_bbox works on a plain Polygon (not just MultiPolygon)."""
    poly = box(5, 5, 6, 6)
    result = extract_polygons_by_bbox(poly, (4.0, 4.0, 7.0, 7.0))
    assert result is not None


def test_extract_polygons_by_bbox_unsupported_type() -> None:
    """extract_polygons_by_bbox returns None for a non-polygon geometry."""
    point = Point(5, 5)
    result = extract_polygons_by_bbox(point, (0.0, 0.0, 10.0, 10.0))
    assert result is None


def test_to_feature_structure() -> None:
    """to_feature produces a valid GeoJSON Feature dict."""
    geom = box(0, 0, 1, 1)
    props = {"unp_index": 42, "name": "Test"}
    feat = to_feature(geom, props)
    assert feat["type"] == "Feature"
    assert "geometry" in feat
    assert feat["properties"] == props


def test_make_properties_full() -> None:
    """make_properties extracts all standard UNP fields."""
    dest = {
        "unp_index": 7,
        "name": "Wonderland",
        "region": "Fantasy",
        "iso_a2": "WL",
        "iso_a3": "WLD",
        "iso_n3": 999,
        "sovereign": "Wonderland",
        "type": "country",
    }
    props = make_properties(dest)
    assert props["unp_index"] == 7
    assert props["name"] == "Wonderland"
    assert props["region"] == "Fantasy"
    assert props["iso_a2"] == "WL"
    assert props["iso_a3"] == "WLD"
    assert props["iso_n3"] == 999
    assert props["sovereign"] == "Wonderland"
    assert props["type"] == "country"


def test_make_properties_missing_optional() -> None:
    """make_properties returns None for missing optional fields."""
    dest = {
        "unp_index": 1,
        "name": "Minimal",
        "region": "Test",
        "sovereign": "Minimal",
        "type": "territory",
    }
    props = make_properties(dest)
    assert props["iso_a2"] is None
    assert props["iso_a3"] is None
    assert props["iso_n3"] is None


def test_get_country_geom_found(subunits_gdf, units_gdf) -> None:
    """get_country_geom finds a geometry by ADM0_A3 code."""
    geom = get_country_geom("TST", subunits_gdf, units_gdf)
    assert geom is not None
    assert geom.area > 0


def test_get_country_geom_not_found(subunits_gdf, units_gdf) -> None:
    """get_country_geom returns None for an unknown code."""
    geom = get_country_geom("ZZZ", subunits_gdf, units_gdf)
    assert geom is None
