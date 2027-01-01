import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", auto_download=["html"])

@app.cell
def _():
    ### Satellite Geometry (Marimo Script)
    # Marimo doesn't support tkinter applications. So, this is a script that just does the calculations and the animation. 
    # Sara Pessognelli 1/1/2027
    #########################################################################################

    import requests
    from datetime import date
    from pathlib import Path
    import os
    from math import sin, cos, atan2, asin, sqrt, pi, radians, degrees
    from datetime import datetime, timezone, timedelta

    ## ===========================================
    # Get the directory containing the current script
    script_dir = Path(__file__).resolve().parent

    # Change the working directory to that folder
    os.chdir(script_dir)
    ## ============================================

    #########################################################################################
    # 1. Pull the TLE from Celestrak, or from the ./TLE directory if already pulled for today!

    def get_celestrak_tle(norad_id):
        print("Selected Satellite NORAD ID: ", norad_id)

        today = date.today()
        tle_file = f"tles/iss-{today}.tle"

        if not Path(tle_file).exists():
            print(f"Downloading {norad_id} TLE from Celestrak...")
            url = "https://celestrak.org/NORAD/elements/gp.php"
            params = {
                "CATNR": norad_id,
                "FORMAT": "TLE",}
            response = requests.get(url, params=params, timeout=15)
            tle = response.text.splitlines()
            tle_data = response.text.strip()


            with open(tle_file, "w", encoding="utf-8") as file:
                file.write(tle_data + "\n")

        else: ## use the file that already exists
            print(f"Opening {norad_id} from {tle_file}...")
            with open(tle_file, 'r') as f:
                # Remove empty lines and strip whitespace
                tle = [line.strip() for line in f if line.strip()]

        print(f"TLE retrieval complete!")
        return tle


    # 2. Parse the TLE(s)

    def epoch_to_datetime(epoch):
        year = int(str(epoch)[:2])
        year = 2000 + year if year < 57 else 1900 + year
        day = float(str(epoch)[2:]) # day of the year
        # 1/1 is 1.0, so subtract 1
        return datetime(year, 1, 1, tzinfo=timezone.utc) + timedelta(days=day - 1)

    d2r = pi/180 # degree to radian
    def tle_parser(tle_list):
        satellite_list = []
        for i in range(0, len(tle_list), 3):
            sat_tle_dict = {
                    "name": tle_list[i],
                    "line1": tle_list[i+1],
                    "line2": tle_list[i+2],

                    # Line 1 Kepler orbital elements

                    "epoch" : epoch_to_datetime(float(tle_list[i+1][18:32])), #example, columns 18-32   
                    
                    # Line 2 Kepler orbital elements

                    "inclination_deg": float(tle_list[i+2][8:16]),
                    "inclination_rad": float(tle_list[i+2][8:16])*d2r,

                    "raan_deg": float(tle_list[i+2][17:25]),
                    "raan_rad": float(tle_list[i+2][17:25])*d2r, 

                    "eccentricity": float("0." + tle_list[i+2][26:33].strip()),

                    "arg_perigee_deg": float(tle_list[i+2][34:42]),
                    "arg_perigee_rad": float(tle_list[i+2][34:42])*d2r,

                    "mean_anomaly_deg": float(tle_list[i+2][43:51]),
                    "mean_anomaly_rad": float(tle_list[i+2][43:51])*d2r,

                    "mean_motion_revs_per_day": float(tle_list[i+2][52:63]),
                    "mean_motion_rads_per_sec": float(tle_list[i+2][52:63])*2*pi/86400
                }

            satellite_list.append(sat_tle_dict)

        if len(satellite_list) == 1:
            return sat_tle_dict

        else:
            return satellite_list

    mu = 398600.4418 #km^3/s^2; Earth's gravatational parameter
    def propogate_kepler(sat_tle_dict, t: datetime):
        # Parsed TLE orbital elements
        n = sat_tle_dict["mean_motion_rads_per_sec"]
        t0 = sat_tle_dict["epoch"]
        M0 = sat_tle_dict["mean_anomaly_rad"]
        e = sat_tle_dict["eccentricity"]

        # 1. Semi-major axis at time t
        a = (mu/n**2)**(1/3)
        # 2. Mean anomaly at time t
        dt = (t - t0).total_seconds() 
        M = (M0 + n*dt) % (2*pi)

        # Newton-Raphson iteration
        # 3. Initial guess: E0 = M (for near circular orbits (our assumption) this converges in 2-4 iterations)
        E = M
        for _ in range(50):
            f = E - e*sin(E) - M
            f_prime = 1.0 - e*cos(E)
            delta = f/f_prime
            E -= delta
            if abs(delta) < 1e-12:
                break
        return E

    def tle_to_eci(sat_tle_dict, t: datetime):
        # Parsed TLE orbital elements
        t0 = sat_tle_dict["epoch"]
        i = sat_tle_dict["inclination_rad"]
        raan = sat_tle_dict["raan_rad"]
        e = sat_tle_dict["eccentricity"]
        argp = sat_tle_dict["arg_perigee_rad"]
        M0 = sat_tle_dict["mean_motion_rads_per_sec"]
        n = sat_tle_dict["mean_motion_rads_per_sec"]

        # 1. Semi-major axis at time t
        a = (mu/n**2)**(1/3)
        # 2. Mean anomaly at time t
        dt = (t - t0).total_seconds() 
        M = (M0 + n*dt) % (2*pi)

        # 3. Kepler's Equation
        E = propogate_kepler(sat_tle_dict, t)

        # 4. 2-D orbital plane corrdinates 
        v = 2* atan2(sqrt(1 + e)*sin(E/2), sqrt(1 - e)*cos(E/2))
        r = a*(1 - e*cos(E))

        x_orb = r*cos(v)
        y_orb = r*sin(v)

        # 5. Rotate the 3-D ECI frame
        X = x_orb*(cos(raan)*cos(argp) - sin(raan)*sin(argp)*cos(i))-y_orb*(cos(raan)*sin(argp) + sin(raan)*cos(argp)*cos(i))
        Y = x_orb*(sin(raan)*cos(argp) + cos(raan)*sin(argp)*cos(i))-y_orb*(sin(raan)*sin(argp) - cos(raan)*cos(argp)*cos(i))
        Z = x_orb*(sin(argp)*sin(i)) + y_orb*(cos(argp)*sin(i))

        return X, Y, Z

    def j_date(date: datetime): # Julian date: count of days (including a fraction/decimal for the time of day) since 1200 1/1/4713 BC (UTC)
        if date.tzinfo is None:
            date = date.replace(tzinfo=timezone.utc)
        else:
            date = date.astimezone(timezone.utc)

        # Unix Epoch (1/1/1970 0000) is Julian date = 2440587.5
        unix_jd = 2440587.5
        return (date.timestamp()/86400) + unix_jd

    j2000 = 2451545.0
    j_century = 365.25 * 100
    def gmst_rad(date: datetime):
        jd = j_date(date)
        date_t = jd - j2000
        t = date_t /  j_century
        gmst_deg = (
            280.46061837
            + 360.98564736629 * date_t
            + 0.000387933 * (t ** 2)
            - (t ** 3) / 38710000.0
        ) % 360.0
        return radians(gmst_deg)

    # WGS84 constants
    mu = 398600.4418 #km^3/s^2; Earth's gravatational parameter
    re = 6378.137 # WGS84 Equatorial radius (km) 
    F_wgs84 = 1.0 / 298.257223563 # WGS84 Earth flattening
    E2_wgs84 =  F_wgs84 * (2.0 - F_wgs84)

    def eci(lat, lon, alt, date):
        lat = radians(lat) # rads
        lon = radians(lon) # rads
        # alt (km)

        # Prime vertical radius of curvature
        n = re/sqrt(1 - E2_wgs84*(sin(lat)**2))

        # Geodetic (ECI) --> ECEF (km)
        ## ECEF
        x = (n + alt)*cos(lat)*cos(lon)
        y = (n + alt)*cos(lat)*sin(lon)
        z = (n*(1 - E2_wgs84) + alt)*sin(lat)

        # Rotate ECEF --> ECI around the z-axiz by GMST
        theta = gmst_rad(date)
        x_eci = cos(theta)*x - sin(theta)*y
        y_eci = sin(theta)*x + cos(theta)*y
        z_eci = z

        return x_eci, y_eci, z_eci

    def azel(sat_eci, lat, lon, alt, date):
        obs_eci = eci(lat, lon, alt, date)

        # LOS vector
        dx = sat_eci[0] - obs_eci[0]
        dy = sat_eci[1] - obs_eci[1]
        dz = sat_eci[2] - obs_eci[2]

        # Rotate LOS vector from ECI --> ECEF
        theta = gmst_rad(date)
        dx_ecef = cos(theta)*dx + sin(theta)*dy
        dy_ecef = -sin(theta)*dx + cos(theta)*dy
        dz_ecef = dz
        
        # Rotate ECEF --> topocentric ENU 
        lat = radians(lat)
        lon = radians(lon)

        E = -sin(lon)*dx_ecef + cos(lon)*dy_ecef
        N = -sin(lat)*cos(lon)*dx_ecef - sin(lat)*sin(lon)*dy_ecef + cos(lat)*dz_ecef
        U = cos(lat)*cos(lon)*dx_ecef + cos(lat)*sin(lon)*dy_ecef + sin(lat)*dz_ecef

        # ENU --> Azimuth, elevation, range
        slant = sqrt(E**2 + N**2 + U**2) # km
        az = degrees(atan2(E,N)) % 360 # degrees
        el = degrees(asin(max(-1, min(1, U/slant)))) # degrees

        return az, el, slant

    ### =========================================================================================================================================
    ### USER INPUTS ###
    ### =========================================================================================================================================
    ### =========================================================================================================================================

    # ## Uncomment for local use!
    # user_address = "Type in your address or ZIP code here!"
    # norad_id = 25544
    # tle = get_celestrak_tle(norad_id=norad_id)

    ### =========================================================================================================================================

    ## Example TLE and observer LLA compatible with Marimo (Python embedded in blog)
    ## Comment out for local use!
    tle0 = "ISS (ZARYA)"
    tle1 = "1 25544U 98067A   26364.50000000  .00016717  00000-0  10270-3 0  9005"
    tle2 = "2 25544  51.6400 208.9163 0006703  35.7921  85.1234 15.50000000480001"
    tle = [tle0,tle1,tle2]
    obs_lat, obs_lon, obs_alt = 38.0293, -78.4767, 0.15  # deg, deg, km

    ### =========================================================================================================================================

    # UTC time zone
    # User can change the date and time!
    ## NOTE: TLEs "expire"-- they are really only accurate for short periods on either side of their epoch.
    year = 2026
    month = 12 
    day = 30
    hour = 16
    minute = 0
    second = 0

    ### =========================================================================================================================================
    # Start Calculations:
    tle = tle_parser(tle)
    obs_time = datetime(year=year, month=month, day=day, hour=hour, minute=minute, second=second, tzinfo=timezone.utc)
    sat_pos_eci = tle_to_eci(tle, obs_time)
    az, el, slant_range = azel(sat_pos_eci, obs_lat, obs_lon, obs_alt, obs_time)

    ### =========================================================================================================================================
    ## OUTPUTS:
    ### =========================================================================================================================================
    print(f"ECI Position (km): X={sat_pos_eci[0]:.2f}, Y={sat_pos_eci[1]:.2f}, Z={sat_pos_eci[2]:.2f}")
    print(f"Azimuth: {az:.2f} deg | Elevation: {el:.2f} deg | Range: {slant_range:.2f} km")