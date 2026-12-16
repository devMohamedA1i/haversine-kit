# geo-haversine-kit

Great-circle distance, initial/final bearing, destination point, midpoint, cross/along-track error, and ellipsoidal Vincenty inverse solutions. Written in Python for geospatial geometry, spatial indexing, and routing, it runs locally and its test suite is fully testable offline.

## Problem

Geo math has two regimes: spherical approximations for speed and ellipsoidal precision for correctness. This kit implements both plus path-relative error measures.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Distance + bearing:

```bash
geo-haversine-kit distance "48.8566,2.3522" "51.5074,-0.1278" --vincenty --json
```

3. Destination point:

```bash
geo-haversine-kit destination "0,0" --bearing 90 --distance-m 111195 --json
```

## Architecture

Haversine uses the numerically stable atan2-free form clamped to the sphere; Vincenty iterates the WGS84 inverse problem to 1e-12 rad with haversine fallback on non-convergence (antipodal). Cross-track sign follows the start→finish bearing convention.

## Usage

```python
from geo_haversine_kit import haversine_m, vincenty_inverse_m

print(haversine_m(0, 0, 1, 0), vincenty_inverse_m(48.85, 2.35, 51.5, -0.12))
```

CLI commands: `distance A B [--vincenty]`, `destination START --bearing DEG --distance-m M`, and `midpoint A B`, each with `--json`. Points are `lat,lon`.

## License

Apache-2.0. See [LICENSE](LICENSE).
