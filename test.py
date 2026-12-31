import math
from datetime import datetime, timezone, timedelta

MU = 398600.4418  # Earth's gravitational parameter (km^3/s^2)

def parse_tle_epoch(epoch_str: str) -> datetime:
    year_short = int(epoch_str[:2])
    year = 2000 + year_short if year_short < 57 else 1900 + year_short
    day_of_year = float(epoch_str[2:])
    return datetime(year, 1, 1, tzinfo=timezone.utc) + timedelta(days=day_of_year - 1)

def solve_kepler(M: float, e: float, tol: float = 1e-12) -> float:
    # E = M if e < 0.8 else math.pi
    
    E = M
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

    # print(n, epoch, M, ecc, a, dt, M)
    print(m0)

    # 3. Solve Kepler's Equation
    E = solve_kepler(M, ecc)

    # print(E)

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

# Example: ISS TLE
tle1 = "1 25544U 98067A   26364.50000000  .00016717  00000-0  10270-3 0  9005"
tle2 = "2 25544  51.6400 208.9163 0006703  35.7921  85.1234 15.50000000480001"

now = datetime(2026, 12, 30, 16, 0, 0, tzinfo=timezone.utc)
x, y, z = tle_to_eci(tle1, tle2, now)
print(f"ECI Position (km): X={x:.2f}, Y={y:.2f}, Z={z:.2f}")
