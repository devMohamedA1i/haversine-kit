import json
import math

from geo_haversine_kit import (
    destination_point,
    haversine_m,
    initial_bearing_deg,
    midpoint,
    vincenty_inverse_m,
)
from geo_haversine_kit.cli import main


def test_known_distances():
    # one degree of latitude ~ 111.195 km on sphere R=6371008.8
    assert abs(haversine_m(0, 0, 1, 0) - 111195.08) < 1.0
    assert abs(haversine_m(0, 0, 0, 180) - math.pi * 6371008.8) < 1.0
    assert haversine_m(48.85, 2.35, 48.85, 2.35) == 0.0
    # Paris -> London haversine vs vincenty close
    h = haversine_m(48.8566, 2.3522, 51.5074, -0.1278)
    v = vincenty_inverse_m(48.8566, 2.3522, 51.5074, -0.1278)
    assert abs(h - v) < 2000
    assert 340000 < v < 350000


def test_bearing_destination_midpoint_roundtrip():
    assert initial_bearing_deg(0, 0, 1, 0) == 0.0
    assert initial_bearing_deg(0, 0, 0, 1) == 90.0
    lat, lon = destination_point(0, 0, 90, 111195.08)
    assert abs(lat) < 0.01 and abs(lon - 1.0) < 0.01
    mlat, mlon = midpoint(0, 0, 2, 2)
    assert abs(mlat - 1.0) < 0.01 and abs(mlon - 1.0) < 0.01


def test_cli(capsys):
    assert main(["distance", "0,0", "0,1", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert abs(payload["distance_m"] - 111195.08) < 1.0
