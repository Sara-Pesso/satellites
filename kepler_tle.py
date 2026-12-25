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

import requests
from datetime import date
from pathlib import Path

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
def tle_parser(tle_list):
    satellite_list = []
    for i in range(0, len(tle_list), 3):
        sat_tle_dict = {
                "name": tle_list[i],
                "line1": tle_list[i+1],
                "line2": tle_list[i+2],
                # Example: slicing Line 2 for specific orbital elements
                "inclination_deg": float(tle_list[i+2][8:16]),
                "raan_deg": float(tle_list[i+2][17:25]),
                "eccentricity": float("0." + tle_list[i+2][26:33].strip()),
                "arg_perigee_deg": float(tle_list[i+2][34:42]),
                "mean_anomaly_deg": float(tle_list[i+2][43:51]),
                "mean_motion_revs_per_day": float(tle_list[i+2][52:63]),
            }

        satellite_list.append(sat_tle_dict)

    if len(satellite_list) == 1:
        return sat_tle_dict

    else:
        return satellite_list


## Test

tle = get_celestrak_tle(norad_id = norad_id)

dict_ = tle_parser(tle)

print(dict_)