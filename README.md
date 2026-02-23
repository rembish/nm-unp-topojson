# nm-unp-topojson

Public-domain TopoJSON world map with **265 polygons** matching the [NomadMania](https://nomadmania.com/) UN+ region list.

## Output Files

| File | Size | Description |
|------|------|-------------|
| `unp-265.json` | ~350 KB | Full-detail TopoJSON, 265 polygon features |
| `unp-265-markers.json` | ~300 KB | Compact variant: tiny territories replaced with Point markers |

## Feature Properties

Each feature carries:

| Property | Type | Description |
|----------|------|-------------|
| `unp_index` | int | NomadMania UN+ region number (1–265, alphabetical) |
| `name` | str | Region name |
| `region` | str | Geographic macro-region (11 regions) |
| `sovereign` | str | Sovereign state |
| `type` | str | `country`, `territory`, `subnational`, `disputed` |
| `iso_a2` | str\|null | ISO 3166-1 alpha-2 |
| `iso_a3` | str\|null | ISO 3166-1 alpha-3 |
| `iso_n3` | int\|null | ISO 3166-1 numeric |
| `marker` | bool | `true` for point features (markers file only) |
| `area_km2` | float | Area in km² (markers file only) |

## Regions

Africa · Antarctica · Asia · Atlantic · Caribbean · Central America · Europe · Middle East · North America · Oceania · South America

## Data Sources

All sources are compatible with public-domain or permissive licensing:

| Source | License | Use |
|--------|---------|-----|
| [Natural Earth 10m](https://github.com/nvkelso/natural-earth-vector) | Public domain | Base polygons |
| [geoBoundaries](https://www.geoboundaries.org/) | CC-BY | Supplementary admin boundaries |

## Build

```bash
# Install dependencies
make venv

# Download Natural Earth shapefiles
make download

# Build merged GeoJSON → simplify → validate
make all
```

### Individual targets

```
make download    Download Natural Earth 10m shapefiles
make build       Run Python build pipeline → output/merged.geojson
make simplify    Run mapshaper → output/unp-265.json
make markers     Build point-marker variant → output/unp-265-markers.json
make validate    Validate output files
make dist        Copy output files to project root
make check       Lint + typecheck + test
make serve       Serve viewer at http://localhost:8000/viewer.html
```

### Tuning simplification

```bash
make simplify SIMPLIFY=5%    # more detail (larger file)
make simplify SIMPLIFY=1%    # more compression (smaller file)
```

## Development

```bash
make venv        # create .venv and install dev dependencies
make check       # ruff + black + mypy + pytest (80% coverage required)
```

## Region Data

All 265 UN+ regions are defined in `regions.csv` with extraction strategy and metadata. Strategies:

| Strategy | Count | Description |
|----------|-------|-------------|
| `direct` | 233 | Select country/territory directly from Natural Earth |
| `admin1` | 10 | Dissolve admin-1 provinces |
| `island_bbox` | 6 | Extract island from parent MultiPolygon by bounding box |
| `disputed` | 5 | Use Natural Earth disputed areas layer |
| `subunit` | 5 | Select from map_subunits layer |
| `group_remainder` | 4 | Country minus subnational features |
| `point` | 2 | Point marker (no polygon) |

## Viewer

Open `viewer.html` in a browser after running `make dist` (or `make serve`):

- Toggle between Full and Markers variants
- Hover features for name, region, sovereign, area
- Zoom and pan with mouse
