"""Spherical and ellipsoidal geodesic math."""

from __future__ import annotations

import math

EARTH_RADIUS_M = 6371008.8
WGS84_A = 6378137.0
WGS84_F = 1 / 298.257223563


def _rad(deg):
    return math.radians(float(deg))


def haversine_m(lat1, lon1, lat2, lon2, radius=EARTH_RADIUS_M):
    dlat = _rad(lat2 - lat1)
    dlon = _rad(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(_rad(lat1)) * math.cos(_rad(lat2)) * math.sin(dlon / 2) ** 2
    )
    return 2 * radius * math.asin(min(1.0, math.sqrt(a)))


def vincenty_inverse_m(lat1, lon1, lat2, lon2, tol=1e-12, max_iter=1000):
    """Ellipsoidal inverse solution (WGS84); falls back to haversine if no converge."""
    a, f = WGS84_A, WGS84_F
    b = a * (1 - f)
    l1, l2 = _rad(lat1), _rad(lat2)
    big_l = _rad(lon2 - lon1)
    u1 = math.atan((1 - f) * math.tan(l1))
    u2 = math.atan((1 - f) * math.tan(l2))
    sin_u1, cos_u1 = math.sin(u1), math.cos(u1)
    sin_u2, cos_u2 = math.sin(u2), math.cos(u2)
    lam = big_l
    for _ in range(max_iter):
        sin_lam, cos_lam = math.sin(lam), math.cos(lam)
        sin_sigma = math.sqrt(
            (cos_u2 * sin_lam) ** 2 + (cos_u1 * sin_u2 - sin_u1 * cos_u2 * cos_lam) ** 2
        )
        if sin_sigma == 0:
            return 0.0
        cos_sigma = sin_u1 * sin_u2 + cos_u1 * cos_u2 * cos_lam
        sigma = math.atan2(sin_sigma, cos_sigma)
        sin_alpha = cos_u1 * cos_u2 * sin_lam / sin_sigma
        cos2_alpha = 1 - sin_alpha**2
        cos2sm = cos_sigma - 2 * sin_u1 * sin_u2 / cos2_alpha if cos2_alpha else 0.0
        c = f / 16 * cos2_alpha * (4 + f * (4 - 3 * cos2_alpha))
        prev_lam = lam
        lam = big_l + (1 - c) * f * sin_alpha * (
            sigma + c * sin_sigma * (cos2sm + c * cos_sigma * (-1 + 2 * cos2sm**2))
        )
        if abs(lam - prev_lam) < tol:
            break
    else:
        return haversine_m(lat1, lon1, lat2, lon2)
    u2_sq = cos2_alpha * (a * a - b * b) / (b * b) if b else 0.0
    big_a = 1 + u2_sq / 16384 * (4096 + u2_sq * (-768 + u2_sq * (320 - 175 * u2_sq)))
    big_b = u2_sq / 1024 * (256 + u2_sq * (-128 + u2_sq * (74 - 47 * u2_sq)))
    delta_sigma = (
        big_b
        * sin_sigma
        * (
            cos2sm
            + big_b
            / 4
            * (
                cos_sigma * (-1 + 2 * cos2sm**2)
                - big_b / 6 * cos2sm * (-3 + 4 * sin_sigma**2) * (-3 + 4 * cos2sm**2)
            )
        )
    )
    return b * big_a * (sigma - delta_sigma)


def initial_bearing_deg(lat1, lon1, lat2, lon2):
    dlon = _rad(lon2 - lon1)
    x = math.sin(dlon) * math.cos(_rad(lat2))
    y = math.cos(_rad(lat1)) * math.sin(_rad(lat2)) - math.sin(_rad(lat1)) * math.cos(
        _rad(lat2)
    ) * math.cos(dlon)
    return (math.degrees(math.atan2(x, y)) + 360) % 360


def final_bearing_deg(lat1, lon1, lat2, lon2):
    return (initial_bearing_deg(lat2, lon2, lat1, lon1) + 180) % 360


def destination_point(lat, lon, bearing_deg, distance_m, radius=EARTH_RADIUS_M):
    delta = distance_m / radius
    theta = _rad(bearing_deg)
    lat1, lon1 = _rad(lat), _rad(lon)
    lat2 = math.asin(
        math.sin(lat1) * math.cos(delta) + math.cos(lat1) * math.sin(delta) * math.cos(theta)
    )
    lon2 = lon1 + math.atan2(
        math.sin(theta) * math.sin(delta) * math.cos(lat1),
        math.cos(delta) - math.sin(lat1) * math.sin(lat2),
    )
    return (round(math.degrees(lat2), 12), round(math.degrees(lon2), 12))


def midpoint(lat1, lon1, lat2, lon2):
    l1, l2 = _rad(lat1), _rad(lat2)
    dlon = _rad(lon2 - lon1)
    bx = math.cos(l2) * math.cos(dlon)
    by = math.cos(l2) * math.sin(dlon)
    lat3 = math.atan2(math.sin(l1) + math.sin(l2), math.sqrt((math.cos(l1) + bx) ** 2 + by**2))
    lon3 = _rad(lon1) + math.atan2(by, math.cos(l1) + bx)
    return (round(math.degrees(lat3), 12), round(math.degrees(lon3), 12))


def cross_track_error_m(lat, lon, start, finish):
    """Signed distance from path start->finish great circle."""
    d13 = haversine_m(start[0], start[1], lat, lon)
    t13 = _rad(initial_bearing_deg(start[0], start[1], lat, lon))
    t12 = _rad(initial_bearing_deg(start[0], start[1], finish[0], finish[1]))
    value = math.asin(max(-1.0, min(1.0, math.sin(d13 / EARTH_RADIUS_M) * math.sin(t13 - t12))))
    return value * EARTH_RADIUS_M


def along_track_m(lat, lon, start, finish):
    d13 = haversine_m(start[0], start[1], lat, lon)
    d_xt = cross_track_error_m(lat, lon, start, finish)
    return EARTH_RADIUS_M * math.acos(
        max(-1.0, min(1.0, math.cos(d13 / EARTH_RADIUS_M) / math.cos(d_xt / EARTH_RADIUS_M)))
    )


def bounds(points):
    lats = [p[0] for p in points or []]
    lons = [p[1] for p in points or []]
    if not lats:
        return None
    return {"min_lat": min(lats), "max_lat": max(lats), "min_lon": min(lons), "max_lon": max(lons)}
