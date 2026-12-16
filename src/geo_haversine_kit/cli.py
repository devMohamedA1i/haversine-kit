"""CLI for geo-haversine-kit."""

from __future__ import annotations

import argparse
import json

from . import __version__
from .core import destination_point, haversine_m, initial_bearing_deg, midpoint, vincenty_inverse_m


def build_parser():
    p = argparse.ArgumentParser(
        prog="geo-haversine-kit", description="Geodesic distance/bearing calculations."
    )
    sub = p.add_subparsers(dest="command", required=True)
    dist = sub.add_parser("distance", help="distance between two lat,lon points")
    dist.add_argument("a")
    dist.add_argument("b")
    dist.add_argument("--vincenty", action="store_true")
    dest = sub.add_parser("destination", help="point at bearing+distance from a start")
    dest.add_argument("start")
    dest.add_argument("--bearing", type=float, required=True)
    dest.add_argument("--distance-m", type=float, required=True)
    mid = sub.add_parser("midpoint", help="great-circle midpoint")
    mid.add_argument("a")
    mid.add_argument("b")
    for cmd in (dist, dest, mid):
        cmd.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def _point(text):
    lat, _, lon = str(text).partition(",")
    return float(lat), float(lon)


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "distance":
        a, b = _point(args.a), _point(args.b)
        fn = vincenty_inverse_m if args.vincenty else haversine_m
        result = {
            "distance_m": round(fn(a[0], a[1], b[0], b[1]), 3),
            "bearing_deg": round(initial_bearing_deg(a[0], a[1], b[0], b[1]), 6),
        }
    elif args.command == "destination":
        lat, lon = destination_point(*_point(args.start), args.bearing, args.distance_m)
        result = {"lat": lat, "lon": lon}
    else:
        lat, lon = midpoint(*_point(args.a), *_point(args.b))
        result = {"lat": lat, "lon": lon}
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
