### Marimo Script
# Marimo doesn't support tkinter applications. So, this is a script that just does the calculations and the animation. 

user_address = "6594 Esmont Road Keene VA 22946"

# UTC tiem zone
syear = 2026
smonth = 12 
sday = 19 
shour = 11
sminute = 4
ssecond = 00

eyear = 2026
emonth = 12 
eday = 19 
ehour = 11
eminute = 11
esecond = 00

sat_name_str = "ISS (ZARYA)"
norad_id = 25544
sat_int = 1 # sec

#TODO: remove logging from terminal and actually make some log files

#########################################################################################

from csv import DictReader
import requests
from datetime import date
from pathlib import Path
import os
from math import *
from datetime import datetime, timezone

## ===========================================
# Get the directory containing the current script
script_dir = Path(__file__).resolve().parent

# Change the working directory to that folder
os.chdir(script_dir)
## ============================================

#########################################################################################
# 1. pull tle from celestrak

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


# 2. parse the tle(s)
d2r = pi/180 # degree to radian
def tle_parser(tle_list):
    satellite_list = []
    for i in range(0, len(tle_list), 3):
        sat_tle_dict = {
                "name": tle_list[i],
                "line1": tle_list[i+1],
                "line2": tle_list[i+2],

                # Line 1 Kepler orbital elements

                "epoch" : float(tle_list[i+1][18:32]), #example, columns 18-32   
                
                # Line 2 Kepler orbital elements

                "inclination_deg": float(tle_list[i+2][8:16]),
                "inclination_rad": sat_tle_dict["inclination_deg"]*d2r,

                "raan_deg": float(tle_list[i+2][17:25]),
                "raan_rad": sat_tle_dict["raan_deg"]*d2r, 

                "eccentricity": float("0." + tle_list[i+2][26:33].strip()),

                "arg_perigee_deg": float(tle_list[i+2][34:42]),
                "arg_perigee_rad": sat_tle_dict["arg_perigee_deg"]*d2r,

                "mean_anomaly_deg": float(tle_list[i+2][43:51]),
                "mean_anomaly_rad": sat_tle_dict["mean_anomaly_deg"]*d2r,

                "mean_motion_revs_per_day": float(tle_list[i+2][52:63]),
                "mean_motion_rads_per_sec": sat_tle_dict["mean_motion_revs_per_day"]*2*pi/84600
            }

        satellite_list.append(sat_tle_dict)

    if len(satellite_list) == 1:
        return sat_tle_dict

    else:
        return satellite_list

def epoch_to_datetime(epoch):
    year = int(str(epoch)[:2])
    year = 2000 + year if year < 57 else 1900 + year
    day = float(str(epoch)[2:]) # day of the year
    # 1/1 is 1.0, so subtract 1
    sec = (day - 1)*86400 # second of the year
    return datetime(year, 1, 1, tzinfo=timezone.utc).timestamp() + sec # seconds into the epoch year (ex., seconds past 0000 1/1/2026 UTC)

mu = 398600.4418 #km^3/s^2; Earth's gravatational parameter
def propogate_kepler(sat_tle_dict, t):
    # Parsed TLE orbital elements
    n = sat_tle_dict["mean_motion_rads_per_sec"]
    t0 = sat_tle_dict["epoch"]
    M0 = sat_tle_dict["mean_motion_rads_per_sec"]
    e = sat_tle_dict["eccentricity"]

    # 1. Semi-major axis at time t
    a = (mu/n**2)**(1/3)
    # 2. Mean anomaly at time t
    dt = t.timestamp() - t0
    M = (M0 + n*dt) % (2*pi)

    # Newton-Raphson iteration
    # 3. Initial guess: E0 = M (for near circular orbits (our assumption) this converges in 2-4 iterations)
    E0 = M 
    for _ in range(100):
       E1 = E0 - ((E0 - e*sin(E0) - M)/(1 - e*cos(E0)))
       E0 -= E1
       if abs(E1) < 1e-12:
           break
    return E0

def tle_to_eci(sat_tle_dict, t):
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
    dt = t.timestamp() - t0
    M = (M0 + n*dt) % (2*pi)

    # 3. Kepler's Equation
    E = propogate_kepler(sat_tle_dict, t)

    # 4. 2-D orbital plane corrdinates 
    nu = 


### =========================================================================================================================================
## Test

tle = get_celestrak_tle(norad_id = norad_id)
dict_ = tle_parser(tle)
print(dict_)