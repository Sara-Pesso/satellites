import math
from datetime import datetime, timezone, timedelta

# Earth & WGS84 Constants
MU = 398600.4418               # Earth's gravitational parameter (km^3/s^2)
WGS84_A = 6378.137             # WGS84 equatorial radius (km)
WGS84_F = 1.0 / 298.257223563  # WGS84 flattening
WGS84_E2 = WGS84_F * (2.0 - WGS84_F)


def parse_tle_epoch(epoch_str: str) -> datetime:
    year_short = int(epoch_str[:2])
    year = 2000 + year_short if year_short < 57 else 1900 + year_short
    day_of_year = float(epoch_str[2:])
    return datetime(year, 1, 1, tzinfo=timezone.utc) + timedelta(days=day_of_year - 1)


def solve_kepler(M: float, e: float, tol: float = 1e-12) -> float:
    E = M# if e < 0.8 else math.pi
    for _ in range(50):
        f = E - e * math.sin(E) - M
        f_prime = 1.0 - e * math.cos(E)
        delta = f / f_prime
        E -= delta
        if abs(delta) < tol:
            break
    return E


def tle_to_eci(line1: str, line2: str, target_time: datetime) -> tuple[float, float, float]:
    # 1. Parse TLE elements
    epoch = parse_tle_epoch(line1[18:32].strip())
    inc = math.radians(float(line2[8:16]))
    raan = math.radians(float(line2[17:25]))
    ecc = float("0." + line2[26:33].strip())
    argp = math.radians(float(line2[34:42]))
    m0 = math.radians(float(line2[43:51]))
    mean_motion_rev_day = float(line2[52:63])

    # 2. Semi-major axis & propagated Mean Anomaly
    n = mean_motion_rev_day * (2.0 * math.pi / 86400.0)
    a = (MU / (n ** 2)) ** (1.0 / 3.0)
    dt = (target_time - epoch).total_seconds()
    M = (m0 + n * dt) % (2.0 * math.pi)

    # 3. Solve Kepler's Equation
    E = solve_kepler(M, ecc)

    # 4. 2D Orbital Plane coordinates
    nu = 2.0 * math.atan2(
        math.sqrt(1.0 + ecc) * math.sin(E / 2.0),
        math.sqrt(1.0 - ecc) * math.cos(E / 2.0)
    )
    r = a * (1.0 - ecc * math.cos(E))
    x_orb = r * math.cos(nu)
    y_orb = r * math.sin(nu)

    # 5. Rotate to 3D ECI frame
    cos_O, sin_O = math.cos(raan), math.sin(raan)
    cos_w, sin_w = math.cos(argp), math.sin(argp)
    cos_i, sin_i = math.cos(inc), math.sin(inc)

    X = x_orb * (cos_O * cos_w - sin_O * sin_w * cos_i) - y_orb * (cos_O * sin_w + sin_O * cos_w * cos_i)
    Y = x_orb * (sin_O * cos_w + cos_O * sin_w * cos_i) - y_orb * (sin_O * sin_w - cos_O * cos_w * cos_i)
    Z = x_orb * (sin_w * sin_i) + y_orb * (cos_w * sin_i)

    return X, Y, Z


def julian_date(dt: datetime) -> float:
    dt_utc = dt.astimezone(timezone.utc)
    y = dt_utc.year
    m = dt_utc.month
    day = (
        dt_utc.day
        + (dt_utc.hour + (dt_utc.minute + (dt_utc.second + dt_utc.microsecond / 1e6) / 60.0) / 60.0) / 24.0
    )
    if m <= 2:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + (a // 4)
    return math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + day + b - 1524.5


def gmst_rad(dt: datetime) -> float:
    jd = julian_date(dt)
    d_tt = jd - 2451545.0
    t = d_tt / 36525.0
    gmst_deg = (
        280.46061837
        + 360.98564736629 * d_tt
        + 0.000387933 * (t ** 2)
        - (t ** 3) / 38710000.0
    ) % 360.0
    return math.radians(gmst_deg)


def observer_eci(lat_deg: float, lon_deg: float, alt_km: float, dt: datetime) -> tuple[float, float, float]:
    lat = math.radians(lat_deg)
    lon = math.radians(lon_deg)
    sin_lat, cos_lat = math.sin(lat), math.cos(lat)

    # Prime vertical radius of curvature
    n = WGS84_A / math.sqrt(1.0 - WGS84_E2 * (sin_lat ** 2))

    # Geodetic -> ECEF (km)
    x_ecef = (n + alt_km) * cos_lat * math.cos(lon)
    y_ecef = (n + alt_km) * cos_lat * math.sin(lon)
    z_ecef = (n * (1.0 - WGS84_E2) + alt_km) * sin_lat
    # print("CHECK:", x_ecef, y_ecef, z_ecef)

    # Rotate ECEF -> ECI around Z-axis by GMST
    theta = gmst_rad(dt)
    # print("CHECK:", theta)
    cos_t, sin_t = math.cos(theta), math.sin(theta)
    x_eci = cos_t * x_ecef - sin_t * y_ecef
    y_eci = sin_t * x_ecef + cos_t * y_ecef
    z_eci = z_ecef
    print("CHECK:", x_eci,y_eci,z_eci)
    return x_eci, y_eci, z_eci


def eci_to_az_el(
    sat_eci: tuple[float, float, float],
    lat_deg: float,
    lon_deg: float,
    alt_km: float,
    dt: datetime
) -> tuple[float, float, float]:
    obs_eci = observer_eci(lat_deg, lon_deg, alt_km, dt)
    # print("CHECK:", obs_eci)

    # Line-of-sight vector in ECI
    dx = sat_eci[0] - obs_eci[0]
    dy = sat_eci[1] - obs_eci[1]
    dz = sat_eci[2] - obs_eci[2]

    # Rotate line-of-sight vector from ECI -> ECEF
    theta = gmst_rad(dt)
    cos_t, sin_t = math.cos(theta), math.sin(theta)
    dx_ecef = cos_t * dx + sin_t * dy
    dy_ecef = -sin_t * dx + cos_t * dy
    dz_ecef = dz

    # Rotate ECEF -> Topocentric ENU (East, North, Up)
    lat = math.radians(lat_deg)
    lon = math.radians(lon_deg)
    sin_lat, cos_lat = math.sin(lat), math.cos(lat)
    sin_lon, cos_lon = math.sin(lon), math.cos(lon)

    east = -sin_lon * dx_ecef + cos_lon * dy_ecef
    north = -sin_lat * cos_lon * dx_ecef - sin_lat * sin_lon * dy_ecef + cos_lat * dz_ecef
    up = cos_lat * cos_lon * dx_ecef + cos_lat * sin_lon * dy_ecef + sin_lat * dz_ecef

    # ENU -> Azimuth, Elevation, Slant Range
    range_km = math.sqrt(east ** 2 + north ** 2 + up ** 2)
    az_deg = math.degrees(math.atan2(east, north)) % 360.0
    el_deg = math.degrees(math.asin(max(-1.0, min(1.0, up / range_km))))

    return az_deg, el_deg, range_km


# Example Usage
tle1 = "1 25544U 98067A   26364.50000000  .00016717  00000-0  10270-3 0  9005"
tle2 = "2 25544  51.6400 208.9163 0006703  35.7921  85.1234 15.50000000480001"

obs_time = datetime(2026, 12, 30, 16, 0, 0, tzinfo=timezone.utc)
obs_lat, obs_lon, obs_alt = 38.0293, -78.4767, 0.15  # deg, deg, km

sat_pos_eci = tle_to_eci(tle1, tle2, obs_time)
az, el, slant_range = eci_to_az_el(sat_pos_eci, obs_lat, obs_lon, obs_alt, obs_time)

print(f"ECI Position (km): X={sat_pos_eci[0]:.2f}, Y={sat_pos_eci[1]:.2f}, Z={sat_pos_eci[2]:.2f}")
print(f"Azimuth: {az:.2f} deg | Elevation: {el:.2f} deg | Range: {slant_range:.2f} km")
