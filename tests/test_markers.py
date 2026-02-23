"""Tests for src/markers.py — markers TopoJSON generator."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import geopandas as gpd
import pytest
from shapely.geometry import Point, box


def _gdf(geoms: list, props: list[dict] | None = None) -> gpd.GeoDataFrame:
    """Build a GeoDataFrame with synthetic geometries and optional properties."""
    if props is None:
        props = [{"name": f"Feature {i}", "unp_index": i + 1} for i in range(len(geoms))]
    return gpd.GeoDataFrame(props, geometry=geoms, crs="EPSG:4326")


# 5°×5° near equator ≈ 300 000 km²  (large — stays as polygon)
LARGE_BOX = box(0.0, 0.0, 5.0, 5.0)
# 0.05°×0.05° near equator ≈ 30 km²  (small — becomes marker)
SMALL_BOX = box(0.0, 0.0, 0.05, 0.05)


# ---------------------------------------------------------------------------
# _sanitize
# ---------------------------------------------------------------------------


class TestSanitize:
    def test_nan_becomes_none(self) -> None:
        from src.markers import _sanitize

        import math

        assert _sanitize(float("nan")) is None

    def test_inf_becomes_none(self) -> None:
        from src.markers import _sanitize

        assert _sanitize(float("inf")) is None

    def test_normal_float_unchanged(self) -> None:
        from src.markers import _sanitize

        assert _sanitize(3.14) == pytest.approx(3.14)

    def test_string_unchanged(self) -> None:
        from src.markers import _sanitize

        assert _sanitize("hello") == "hello"

    def test_none_unchanged(self) -> None:
        from src.markers import _sanitize

        assert _sanitize(None) is None

    def test_numpy_scalar_converted(self) -> None:
        from src.markers import _sanitize

        import numpy as np

        result = _sanitize(np.int64(42))
        assert result == 42
        assert isinstance(result, int)


# ---------------------------------------------------------------------------
# build_markers_collection — Point inputs
# ---------------------------------------------------------------------------


class TestBuildMarkersCollectionPoints:
    def test_point_goes_to_point_features(self) -> None:
        from src.markers import build_markers_collection

        _, point_features = build_markers_collection(_gdf([Point(10.0, 20.0)]))
        assert len(point_features) == 1

    def test_polygon_collection_empty_for_point_input(self) -> None:
        from src.markers import build_markers_collection

        poly_coll, _ = build_markers_collection(_gdf([Point(10.0, 20.0)]))
        assert poly_coll["features"] == []

    def test_point_gets_marker_true(self) -> None:
        from src.markers import build_markers_collection

        _, point_features = build_markers_collection(_gdf([Point(10.0, 20.0)]))
        assert point_features[0]["properties"]["marker"] is True

    def test_point_geometry_preserved(self) -> None:
        from src.markers import build_markers_collection

        _, point_features = build_markers_collection(_gdf([Point(-130.09, -25.07)]))
        coords = point_features[0]["geometry"]["coordinates"]
        assert coords[0] == pytest.approx(-130.09)
        assert coords[1] == pytest.approx(-25.07)


# ---------------------------------------------------------------------------
# build_markers_collection — Small polygon
# ---------------------------------------------------------------------------


class TestBuildMarkersCollectionSmall:
    def test_small_polygon_becomes_marker(self) -> None:
        from src.markers import build_markers_collection

        _, point_features = build_markers_collection(_gdf([SMALL_BOX]))
        assert len(point_features) == 1

    def test_small_polygon_polygon_collection_empty(self) -> None:
        from src.markers import build_markers_collection

        poly_coll, _ = build_markers_collection(_gdf([SMALL_BOX]))
        assert poly_coll["features"] == []

    def test_small_polygon_becomes_point_geometry(self) -> None:
        from src.markers import build_markers_collection

        _, pf = build_markers_collection(_gdf([SMALL_BOX]))
        assert pf[0]["geometry"]["type"] == "Point"

    def test_small_polygon_gets_area_km2(self) -> None:
        from src.markers import build_markers_collection

        _, pf = build_markers_collection(_gdf([SMALL_BOX]))
        assert "area_km2" in pf[0]["properties"]
        assert pf[0]["properties"]["area_km2"] > 0


# ---------------------------------------------------------------------------
# build_markers_collection — Large polygon
# ---------------------------------------------------------------------------


class TestBuildMarkersCollectionLarge:
    def test_large_polygon_stays_polygon(self) -> None:
        from src.markers import build_markers_collection

        poly_coll, pf = build_markers_collection(_gdf([LARGE_BOX]))
        assert len(poly_coll["features"]) == 1
        assert len(pf) == 0

    def test_large_polygon_gets_marker_false(self) -> None:
        from src.markers import build_markers_collection

        poly_coll, _ = build_markers_collection(_gdf([LARGE_BOX]))
        assert poly_coll["features"][0]["properties"]["marker"] is False

    def test_large_polygon_gets_area_km2(self) -> None:
        from src.markers import build_markers_collection

        poly_coll, _ = build_markers_collection(_gdf([LARGE_BOX]))
        assert poly_coll["features"][0]["properties"]["area_km2"] > 0


# ---------------------------------------------------------------------------
# build_markers_collection — Mixed inputs
# ---------------------------------------------------------------------------


class TestBuildMarkersCollectionMixed:
    def test_mixed_split(self) -> None:
        from src.markers import build_markers_collection

        poly_coll, pf = build_markers_collection(
            _gdf([LARGE_BOX, SMALL_BOX, Point(5.0, 5.0)])
        )
        assert len(poly_coll["features"]) == 1
        assert len(pf) == 2

    def test_empty_geometry_skipped(self) -> None:
        from src.markers import build_markers_collection
        from shapely.geometry import Polygon

        empty = Polygon()
        poly_coll, pf = build_markers_collection(_gdf([empty, LARGE_BOX]))
        assert len(poly_coll["features"]) == 1
        assert len(pf) == 0

    def test_result_type_is_feature_collection(self) -> None:
        from src.markers import build_markers_collection

        poly_coll, _ = build_markers_collection(_gdf([LARGE_BOX]))
        assert poly_coll["type"] == "FeatureCollection"


# ---------------------------------------------------------------------------
# _quantize
# ---------------------------------------------------------------------------


class TestQuantize:
    def test_roundtrip(self) -> None:
        from src.markers import _quantize

        transform = {"scale": [0.01, 0.005], "translate": [-180.0, -90.0]}
        lon, lat = 45.0, 30.0
        qx, qy = _quantize(lon, lat, transform)
        recovered_lon = qx * transform["scale"][0] + transform["translate"][0]
        recovered_lat = qy * transform["scale"][1] + transform["translate"][1]
        assert recovered_lon == pytest.approx(lon, abs=0.01)
        assert recovered_lat == pytest.approx(lat, abs=0.005)

    def test_origin(self) -> None:
        from src.markers import _quantize

        transform = {"scale": [1.0, 1.0], "translate": [0.0, 0.0]}
        assert _quantize(0.0, 0.0, transform) == [0, 0]


# ---------------------------------------------------------------------------
# inject_points
# ---------------------------------------------------------------------------


class TestInjectPoints:
    def _make_topology(self, tmp_path: Path, with_transform: bool = True) -> Path:
        topology: dict = {
            "type": "Topology",
            "objects": {"polygons": {"type": "GeometryCollection", "geometries": []}},
            "arcs": [],
        }
        if with_transform:
            topology["transform"] = {"scale": [0.001, 0.001], "translate": [-180.0, -90.0]}

        p = tmp_path / "topo.json"
        p.write_text(json.dumps(topology))
        return p

    def test_inject_adds_points_object(self, tmp_path: Path) -> None:
        from src.markers import inject_points

        path = self._make_topology(tmp_path)
        feat = {"geometry": {"coordinates": [10.0, 20.0]}, "properties": {"name": "X"}}
        inject_points(path, [feat])
        with path.open() as f:
            topo = json.load(f)
        assert "points" in topo["objects"]

    def test_inject_correct_geometry_count(self, tmp_path: Path) -> None:
        from src.markers import inject_points

        path = self._make_topology(tmp_path)
        feats = [
            {"geometry": {"coordinates": [10.0, 20.0]}, "properties": {}},
            {"geometry": {"coordinates": [30.0, 40.0]}, "properties": {}},
        ]
        inject_points(path, feats)
        with path.open() as f:
            topo = json.load(f)
        assert len(topo["objects"]["points"]["geometries"]) == 2

    def test_inject_quantizes_coordinates(self, tmp_path: Path) -> None:
        from src.markers import inject_points

        path = self._make_topology(tmp_path)
        feat = {"geometry": {"coordinates": [0.0, 0.0]}, "properties": {}}
        inject_points(path, [feat])
        with path.open() as f:
            topo = json.load(f)
        coords = topo["objects"]["points"]["geometries"][0]["coordinates"]
        # With transform scale=0.001, translate=-180,-90: quantized 0,0 → (180000, 90000)
        assert coords == [180000, 90000]

    def test_inject_no_transform_uses_raw_coords(self, tmp_path: Path) -> None:
        from src.markers import inject_points

        path = self._make_topology(tmp_path, with_transform=False)
        feat = {"geometry": {"coordinates": [45.0, 30.0]}, "properties": {}}
        inject_points(path, [feat])
        with path.open() as f:
            topo = json.load(f)
        coords = topo["objects"]["points"]["geometries"][0]["coordinates"]
        assert coords[0] == pytest.approx(45.0)
        assert coords[1] == pytest.approx(30.0)


# ---------------------------------------------------------------------------
# run_mapshaper
# ---------------------------------------------------------------------------


class TestRunMapshaper:
    def test_raises_on_nonzero_exit(self, tmp_path: Path) -> None:
        from src.markers import run_mapshaper

        fake_result = MagicMock()
        fake_result.returncode = 1
        fake_result.stderr = "mapshaper error"
        fake_result.stdout = ""

        with patch("src.markers.subprocess.run", return_value=fake_result):
            with pytest.raises(RuntimeError, match="mapshaper failed"):
                run_mapshaper(tmp_path / "in.geojson", tmp_path / "out.json")

    def test_success_no_exception(self, tmp_path: Path) -> None:
        from src.markers import run_mapshaper

        fake_result = MagicMock()
        fake_result.returncode = 0
        fake_result.stdout = ""
        fake_result.stderr = ""

        with patch("src.markers.subprocess.run", return_value=fake_result):
            run_mapshaper(tmp_path / "in.geojson", tmp_path / "out.json")


# ---------------------------------------------------------------------------
# main()
# ---------------------------------------------------------------------------


class TestMain:
    def test_raises_file_not_found(self, tmp_path: Path) -> None:
        from src.markers import main

        with patch("src.markers.MERGED_GEOJSON", tmp_path / "missing.geojson"):
            with pytest.raises(FileNotFoundError):
                main()

    def test_main_runs_pipeline(self, tmp_path: Path) -> None:
        from src.markers import main

        # Write a minimal merged.geojson
        geojson = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "geometry": {"type": "Polygon", "coordinates": [
                        [[0, 0], [5, 0], [5, 5], [0, 5], [0, 0]]
                    ]},
                    "properties": {"unp_index": 1, "name": "Big"},
                }
            ],
        }
        merged = tmp_path / "merged.geojson"
        merged.write_text(json.dumps(geojson))

        markers_topo_path = tmp_path / "unp-265-markers.json"

        full_topo = {
            "type": "Topology",
            "transform": {"scale": [0.001, 0.001], "translate": [-180.0, -90.0]},
            "objects": {"polygons": {"type": "GeometryCollection", "geometries": [
                {"type": "Polygon", "arcs": [[0]], "properties": {"unp_index": 1, "name": "Big"}}
            ]}},
            "arcs": [[[0, 0], [0, 0]]],
        }

        def fake_mapshaper(inp: Path, out: Path, simplify: str = "3%") -> None:
            out.write_text(json.dumps(full_topo))

        full_topo_path = tmp_path / "unp-265.json"
        full_topo_path.write_text(json.dumps(full_topo))

        with (
            patch("src.markers.MERGED_GEOJSON", merged),
            patch("src.markers.MARKERS_GEOJSON", tmp_path / "merged-markers.geojson"),
            patch("src.markers.MARKERS_TOPOJSON", markers_topo_path),
            patch("src.markers.OUTPUT_DIR", tmp_path),
            patch("src.markers.run_mapshaper", side_effect=fake_mapshaper),
        ):
            main()

        assert markers_topo_path.exists()
        with markers_topo_path.open() as f:
            topo = json.load(f)
        assert "points" in topo["objects"]
