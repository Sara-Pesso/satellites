### USER DEFAULTS (for testing purposes!)

user_address = "6594 Esmont Road Keene VA 22946"
start_time = 110500 # UTC
start_date = 20261219
end_time = 111100 # UTC
end_date = 20261219
sat_name_str = "ISS (ZARYA)"
sat_int = 1 # sec

#TODO: remove logging from terminal and actually make some log files

#########################################################################################
import sys
from csv import DictReader
import requests
from math import *
from geopy.geocoders import Nominatim
from skyfield.api import load, EarthSatellite
from geometry import *
from gis import *

re = 6378 # km; radius of Earth (assuming spherical Earth)

def address_func(address_input): 
    ##"Set Address"
    ##(1) print the text entry by the address_label
    print("Address Entered: " + address_input)

    ##(2)  find that addresses lat/lon, print by address_latlon_label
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
        print("Latitude: " ,lat,"\nLongtitude: " ,lon)
        print("Used Zipcode for LLA")

    print("Address set!")
    return float(lat), float(lon)

## Create a dictionary with Celestrak Satellite catalogue info (downloaded as csv from: https://celestrak.org/satcat/search.php)
satcat_dict = {}
with open('satcat.csv', 'r') as file:
    csv_reader = DictReader(file)
    for row in csv_reader:
        satcat_dict[row[list(row.keys())[0]]] = row

## User select satellite from the list or enter the satelite name
satellite_list = list(satcat_dict.keys())

def geometry_calc(satellite_str):
    ## Grab satellite norad id
    try:
        norad_id = satcat_dict[satellite_str]['NORAD_CAT_ID']
        print("Selected satellite: " + satellite_str + ", " + "NORAD ID: " + norad_id)
    except:
        print("Satellite not available: ending script. Check spelling.")
        sys.exit(1)

    ##grab satellite tle
    url = "https://celestrak.org/NORAD/elements/gp.php"
    params = {"CATNR": norad_id,"FORMAT": "TLE",}
    response = requests.get(url, params=params, timeout=15)
    tle = response.text.splitlines()

    ts = load.timescale()
    year, month, day, hour, minute, second = int(start_date[0:4]),int(start_date[4:6]),int(start_date[6:]), int(start_time[0:2]),int(start_time[2:4]), int(start_time[4:])
    print("Start Date/Time:", year, month, day, hour, minute, second)
    datetime = ts.utc(year, month, day, hour, minute, second)

    ##Skyfield satellite object
    sat_obj = EarthSatellite(tle[1], tle[2], sat_name_str, ts)

    ## Satellite position
    position = sat_obj.at(datetime)
    ecef = position.itrf_xyz()##ECEF = Earth centered, Earth frame
    print(ecef)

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
    # get the address ECEF coords
    lat_a, lon_a = address_func(user_address)

    ## check that the user can actually see the satellite!
    LOS, lambda_0a, lambda_0s, lambda_, phia, phis, thetaa, thetas, range_, ela, aza = LOS_geometry(lat_a,lon_a,0, lat_s,lon_s,alt_s) ##address assumed alt = 0 km
    
    ## Look angle calcs
    az = aza*180/pi
    el = ela*180/pi  ## convert to degrees

    print("Calculations complete!")
    return LOS, range_, az, el

def view_window():
    ## Grab satellite norad id
    norad_id = satcat_dict[sat_name_str]['NORAD_CAT_ID']
    print("Selected satellite: " + sat_name_str + ", " + "NORAD ID: " + norad_id)
    
    ##grab satellite tle
    url = "https://celestrak.org/NORAD/elements/gp.php"
    params = {
        "CATNR": norad_id,
        "FORMAT": "TLE",}
    response = requests.get(url, params=params, timeout=15)
    tle = response.text.splitlines()

    ## Parse date/time info
    ts = load.timescale()
    
    syear, smonth, sday, shour, sminute, ssecond = int(start_date[0:4]),int(start_date[4:6]),int(start_date[6:]), int(start_time[0:2]),int(start_time[2:4]), int(start_time[4:])
    eyear, emonth, eday, ehour, eminute, esecond = int(end_date[0:4]),int(end_date[4:6]),int(end_date[6:]), int(end_time[0:2]),int(end_time[2:4]), int(end_time[4:])

    start_datetime = ts.utc(syear, smonth, sday, shour, sminute, ssecond)
    edatetime = ts.utc(eyear, emonth, eday, ehour, eminute, esecond)

    total_interval = round((edatetime-start_datetime)*24*60*60)

    ##Skyfield satellite object
    sat_obj = EarthSatellite(tle[1], tle[2], sat_name_str, ts)

    geometry_info_dict = {}
    satellite_position_dict = {}
    for s in range(0,total_interval, int(sat_int)): #from 0 (start interval) - end of interval, iterating by x sec.
        ## Satellite position at interval time s
        position = sat_obj.at(ts.utc(syear, smonth, sday, shour, sminute, ssecond+s))
        ecef = position.itrf_xyz()##ECEF = Earth centered, Earth frame
        print(ecef)

        ## Grab the ECEF Cartesian coordinates from the satellite's propagator
        xs, ys, zs = ecef.km[0], ecef.km[1], ecef.km[2]
        ## Convert to spherical (lat/lon) coordinates
        rs = sqrt(xs**2 + ys**2 + zs**2) ## wrt Earth's center
        lat_s = 90 - acos(zs/rs)*(180/pi)
        lon_s = atan2(ys,xs)*180/pi
        alt_s = rs - re
        result = str(lat_s)+", "+ str(lon_s)+", "+ str(alt_s)
        print("Satellite LLA: "+ result)

        satellite_position_dict[s] = (lat_s,lon_s,alt_s,xs,ys,zs)
        # print(satellite_position_dict)

        ## Calculate the view angle (address-to-satellite view angle; azimuth/elevation)
        # get the address ECEF coords
        lat_a, lon_a = address_func(user_address)

        ## check that the user can actually see the satellite!
        LOS, lambda_0a, lambda_0s, lambda_, phia, phis, thetaa, thetas, range_, ela, aza = LOS_geometry(lat_a,lon_a,0, lat_s,lon_s,alt_s) ##address assumed alt = 0 km
    
        ## Look angle calcs
        az = aza*180/pi
        el = ela*180/pi  ## convert to degrees

        geometry_info_dict[s] = (LOS, lambda_0a, lambda_0s, lambda_, phia, phis, thetaa, thetas, range_, ela, aza)
        # print(geometry_info_dict)

        if s == 0: #only display for time 0 (for now! TODO: make it so the first time info the satellite is visible during the user defined interval is displayed)
            print("LOS:" + str(LOS))
            print("Range (km):" + str(range_))
            print("User Az (to Satellite):" + str(az))
            print("User El (to Satellite):" + str(el))

        print("Calculations complete!")
        #TODO: if s(0) LOS==true, working backwards to find the true start of the view window
        #TODO: if (s(e)) LOS==true, continue iterating to find true end of the view window
        #TODO: maybe remove end date/time user input? Just find the closest view window to the give date/time
    
    ### adding in the map to tkinter gui!!
    SatelliteAnimation(geometry_info_dict, satellite_position_dict, lat_a, lon_a, time_step=sat_int)

## Main loop
if __name__ == '__main__':
    view_window()