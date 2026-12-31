from datetime import timezone, datetime
import math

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

obs_time = datetime(2026, 12, 30, 16, 0, 0, tzinfo=timezone.utc)

print(julian_date(obs_time))