"""Tests for validate.py — output validation."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

import validate

# Canonical index set: 1-265 minus #58 (Crimea merged into Ukraine)
_VALID_IDX: set[int] = set(range(1, 266)) - {58}


def _write_geojson(path: Path, features: list) -> None:
    path.write_text(json.dumps({"type": "FeatureCollection", "features": features}))


def _write_topojson(path: Path, geometries: list) -> None:
    path.write_text(json.dumps({
        "type": "Topology",
        "objects": {"regions": {"type": "GeometryCollection", "geometries": geometries}},
        "arcs": [],
    }))


def _make_feature(idx: int, name: str = "Test", geom: dict | None = None) -> dict:
    if geom is None:
        geom = {"type": "Polygon", "coordinates": [[[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]]}
    return {
        "type": "Feature",
        "geometry": geom,
        "properties": {
            "unp_index": idx,
            "name": name,
            "region": "Test Region",
            "sovereign": "Testland",
            "type": "country",
        },
    }


# ---------------------------------------------------------------------------
# validate_geojson
# ---------------------------------------------------------------------------


def test_validate_geojson_all_264(tmp_path: Path) -> None:
    """validate_geojson returns True when all 264 features are valid."""
    features = [_make_feature(i) for i in sorted(_VALID_IDX)]
    path = tmp_path / "merged.geojson"
    _write_geojson(path, features)
    with patch("validate._valid_indices", return_value=_VALID_IDX):
        assert validate.validate_geojson(path) is True


def test_validate_geojson_wrong_count(tmp_path: Path) -> None:
    """validate_geojson returns False when feature count is not 264."""
    features = [_make_feature(i) for i in range(1, 100)]
    path = tmp_path / "merged.geojson"
    _write_geojson(path, features)
    with patch("validate._valid_indices", return_value=_VALID_IDX):
        assert validate.validate_geojson(path) is False


def test_validate_geojson_duplicate_index(tmp_path: Path) -> None:
    """validate_geojson returns False on duplicate unp_index."""
    features = [_make_feature(i) for i in sorted(_VALID_IDX)]
    features[1] = _make_feature(sorted(_VALID_IDX)[0])  # duplicate first index
    path = tmp_path / "merged.geojson"
    _write_geojson(path, features)
    with patch("validate._valid_indices", return_value=_VALID_IDX):
        assert validate.validate_geojson(path) is False


def test_validate_geojson_missing_prop(tmp_path: Path) -> None:
    """validate_geojson returns False when a required property is missing."""
    features = [_make_feature(i) for i in sorted(_VALID_IDX)]
    del features[0]["properties"]["sovereign"]
    path = tmp_path / "merged.geojson"
    _write_geojson(path, features)
    with patch("validate._valid_indices", return_value=_VALID_IDX):
        assert validate.validate_geojson(path) is False


def test_validate_geojson_missing_geometry(tmp_path: Path) -> None:
    """validate_geojson returns False when a feature has no geometry."""
    features = [_make_feature(i) for i in sorted(_VALID_IDX)]
    features[0]["geometry"] = None
    path = tmp_path / "merged.geojson"
    _write_geojson(path, features)
    with patch("validate._valid_indices", return_value=_VALID_IDX):
        assert validate.validate_geojson(path) is False


def test_validate_geojson_missing_unp_index(tmp_path: Path) -> None:
    """validate_geojson handles a feature with no unp_index gracefully."""
    features = [_make_feature(i) for i in sorted(_VALID_IDX)]
    del features[0]["properties"]["unp_index"]
    path = tmp_path / "merged.geojson"
    _write_geojson(path, features)
    with patch("validate._valid_indices", return_value=_VALID_IDX):
        assert validate.validate_geojson(path) is False


# ---------------------------------------------------------------------------
# validate_topojson
# ---------------------------------------------------------------------------


def test_validate_topojson_264(tmp_path: Path) -> None:
    """validate_topojson returns True when exactly 264 geometries are present."""
    geoms = [{"type": "Polygon", "arcs": [[i]]} for i in range(264)]
    path = tmp_path / "unp-265.json"
    _write_topojson(path, geoms)
    assert validate.validate_topojson(path) is True


def test_validate_topojson_wrong_count(tmp_path: Path) -> None:
    """validate_topojson returns False for non-264 geometry count."""
    geoms = [{"type": "Polygon", "arcs": [[i]]} for i in range(100)]
    path = tmp_path / "unp-265.json"
    _write_topojson(path, geoms)
    assert validate.validate_topojson(path) is False


def test_validate_topojson_large_file_warning(tmp_path: Path, capsys) -> None:
    """validate_topojson warns when file size exceeds 600 KB."""
    # Write a file > 600 KB
    geoms = [{"type": "Polygon", "arcs": [[i]], "padding": "x" * 3000} for i in range(264)]
    path = tmp_path / "unp-265.json"
    _write_topojson(path, geoms)
    validate.validate_topojson(path)
    captured = capsys.readouterr()
    assert "WARNING" in captured.out


# ---------------------------------------------------------------------------
# main()
# ---------------------------------------------------------------------------


def test_main_passes(tmp_path: Path) -> None:
    """main() exits 0 when both files are valid."""
    features = [_make_feature(i) for i in sorted(_VALID_IDX)]
    geojson_path = tmp_path / "merged.geojson"
    _write_geojson(geojson_path, features)

    geoms = [{"type": "Polygon", "arcs": [[i]]} for i in range(264)]
    topojson_path = tmp_path / "unp-265.json"
    _write_topojson(topojson_path, geoms)

    with (
        patch("validate.OUTPUT_DIR", tmp_path),
        patch("validate._valid_indices", return_value=_VALID_IDX),
        patch("sys.exit") as mock_exit,
    ):
        validate.main()
        mock_exit.assert_not_called()


def test_main_fails_missing_geojson(tmp_path: Path) -> None:
    """main() exits 1 when merged.geojson is missing."""
    geoms = [{"type": "Polygon", "arcs": [[i]]} for i in range(264)]
    topojson_path = tmp_path / "unp-265.json"
    _write_topojson(topojson_path, geoms)

    with (
        patch("validate.OUTPUT_DIR", tmp_path),
        pytest.raises(SystemExit) as exc,
    ):
        validate.main()
    assert exc.value.code == 1


def test_main_fails_invalid_geojson(tmp_path: Path) -> None:
    """main() exits 1 when merged.geojson has errors."""
    features = [_make_feature(i) for i in range(1, 200)]  # only 199, not 265
    geojson_path = tmp_path / "merged.geojson"
    _write_geojson(geojson_path, features)

    with (
        patch("validate.OUTPUT_DIR", tmp_path),
        pytest.raises(SystemExit) as exc,
    ):
        validate.main()
    assert exc.value.code == 1
