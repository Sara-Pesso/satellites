### Marimo Script
# Marimo doesn't support tkinter applications. So, this is a script that just does the calculations and the animation. 

user_address = "6594 Esmont Road Keene VA 22946"

# UTC tiem zone
year = 2026
month = 12 
day = 19 
hour = 11
minute = 9
second = 00

sat_name_str = "ISS (ZARYA)"

#TODO: remove logging from terminal and actually make some log files

## =================================================================================================
from csv import DictReader
from math import *
from geopy.geocoders import Nominatim
from skyfield.api import load, EarthSatellite
import requests

from geometry import *
from gis import *

import os
from pathlib import Path

######
# Get the directory containing the current script
script_dir = Path(__file__).resolve().parent

# Change the working directory to that folder
os.chdir(script_dir)
######

re = 6378 # km; radius of Earth (assuming spherical Earth)

def address_func(address_input): 
    ## "Set Address"
    print("Address: " + address_input)
    ## Find that addresses lat/lon, print by address_latlon_label

    try: 
        geolocator = Nominatim(user_agent="my_user_agent")
        loc = geolocator.geocode(address_input)
        print("Latitude: " ,loc.latitude,"\nLongtitude: " ,loc.longitude)
        lat, lon = loc.latitude, loc.longitude
        print("Used GeoPy for address LLA")
    except:
        clean_str = address_input.rstrip()
        zipcode = clean_str[-5:]
        LL = ZipcodeLLA('us', zipcode)
        lat,lon = LL['lat'], LL['lon']
        print("Used Zipcode for LLA")

    print("Address set!")
    return float(lat), float(lon)

def grab_tle():
## Grab satellite norad id
    norad_id = satcat_dict[sat_name_str]['NORAD_CAT_ID']
    print("Selected satellite: " + sat_name_str + ", " + "NORAD ID: " + norad_id)

    ## Grab satellite tle
    url = "https://celestrak.org/NORAD/elements/gp.php"
    params = {
        "CATNR": norad_id,
        "FORMAT": "TLE",}
    response = requests.get(url, params=params)
    tle = response.text.splitlines()
    print(tle)

    print("Satellite TLE")
    print(tle[1], tle[2])

    return tle

def tle_parser_kepler():
    # epoch = #t_0
    return

## Create a dictionary with Celestrak Satellite catalogue info (downloaded as csv from: https://celestrak.org/satcat/search.php)
satcat_dict = {}
with open('satcat.csv', 'r') as file:
    csv_reader = DictReader(file)
    for row in csv_reader:
        satcat_dict[row[list(row.keys())[0]]] = row

## User select satellite from the list or enter the satelite name
satellite_list = list(satcat_dict.keys())

def geometry_calc():

    tle = grab_tle()

    ## Parse date/time info
    ts = load.timescale()
    print("Date/Time:", year, month, day, hour, minute, second)
    datetime = ts.utc(year, month, day, hour, minute, second)

    ## Skyfield satellite object
    ## Uses the SGP4 propogator 
    sat_obj = EarthSatellite(tle[1], tle[2], sat_name_str, ts)

    ## Satellite position
    position = sat_obj.at(datetime)
    ecef = position.itrf_xyz() # ECEF = Earth centered, Earth frame

    ## Grab the ECEF Cartesian coordinates from the satellite's propagator
    xs, ys, zs = ecef.km[0], ecef.km[1], ecef.km[2]

    ## Convert to spherical (lat/lon) coordinates
    rs = sqrt(xs**2 + ys**2 + zs**2) ## wrt Earth's center
    lat_s = 90 - acos(zs/rs)*(180/pi)
    lon_s = atan2(ys,xs)*180/pi
    alt_s = rs - re
    result = str(lat_s)+", "+ str(lon_s)+", "+ str(alt_s)
    print("Satellite LLA: "+ result)

    ## Calculate the view angle (address-to-satellite view angle; azimuth/elevation)
    # Get the address ECEF coords
    lat_a, lon_a = address_func(user_address)

    ## check that the user can actually see the satellite!
    LOS, lambda_0a, lambda_0s, lambda_, phia, phis, thetaa, thetas, range_, ela, aza = LOS_geometry(lat_a,lon_a,0, lat_s,lon_s,alt_s) # Address assumed alt = 0 km
    
    ## Look angle calcs
    az = aza*180/pi
    el = ela*180/pi  ## convert to degrees

    # Print results!

    print("============================ FINAL VIEWING ANGLES! ========================")
    print("LOS", LOS)
    print("Range (km):", range_)
    print("User Az (to Satellite):", az)
    print("User El (to Satellite):", el)    

## Main loop
geometry_calc()