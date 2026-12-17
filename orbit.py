""" From Space Mission Geometry, pg. 116"""

from math import *
import numpy as np
import matplotlib.pyplot as plt
RE = 6378 #km; radius of Earth
mu = 398600.4415
wE = 0.00417807 #deg/s; rotational velocity of earth on it's axis
rpd = pi/180

#====================================================================
"""User Parameters"""
total_time = 12000 #seconds
inclination = 60 #degrees
period = 120*60 #seconds
#====================================================================
# For circular orbit, with
# i = inclination
# latss = subsatellite latitude
# lonss = "" longitude
# t = time since crossing equator (northbound)
# w = angular velocity of satellite
# P = orbital period (minutes)
# Vg = ground track velocity

def satLLA_P(i, P, t):
    # Gives the LLA for a satellite with a circular orbit as a function of t (time)
    w = 6/P 
    # Vg = 2*pi*RE/P
    slat = asin(sin(i)*sin(w*t))
    tan_ = cos(i)*tan(w*t)
    slon = atan(tan_) - wE*t
    # print(slon/rpd, slat/rpd)
    return slat, slon

def satLLA_w(i, w, t):
    # Gives the LLA for a satellite with a circular orbit as a function of t (time)
    # t = time since passing equator heading North
    P = 2*pi/w
    # Vg = 2*pi*RE/P
    slat = asin(sin(i)*sin(w*t))
    tan_ = cos(i)*tan(w*t)
    slon = atan(tan_) - wE*t
    # print(slon/rpd, slat/rpd)
    return slat, slon

def R1(theta):
    R1 = [[1,0,0],
          [0,cos(theta),-sin(theta)],
          [0,sin(theta),cos(theta)]]
    R1 = np.array(R1)
    return R1

def R2(theta):
    R2 = [[cos(theta),0,sin(theta)],
          [0,1,0],
          [-sin(theta), 0, cos(theta)]]
    R2 = np.array(R2)
    return R2

def R3(theta):
    R3 = [[cos(theta), -sin(theta), 0],
          [sin(theta), cos(theta), 0],
          [0,0,1]]
    R3 = np.array(R3)
    return R3

def circular_orbit(alt, i, raan, ta):
    # from:  https://www.youtube.com/watch?v=ZiLxfVevkI8&t=164s
    a = RE + alt #semi major axis; km
    i = rpd*i #convert to radians
    raan = rpd*raan
    ta = ta*rpd

    h = sqrt(mu*a) #angular momentum
    rp_mag = h**2/mu
    rp = rp_mag*np.array([cos(ta), sin(ta), 0])

    vp_mag = mu/h
    vp = vp_mag*np.array([-sin(ta), cos(ta), 0])
    #note: rp, vp in perifocal frame

    #convert to eci
    r = R3(raan) @ R1(i) @ rp
    v = R3(raan) @ R1(i) @ vp
    return r,v

def current_true_anaomaly(alt, ta_0, scenario_time):
    #angular velocity or mean motion (rad/s)
    w = sqrt(mu/(RE+alt)**3)
    #period (s)
    P = 2*pi/w

    t_o = scenario_time % P #time in current orbit

    ta_t = ta_0 + w*t_o
    #true anomaly at time=t (with in orbital period) = initial ta + w*(t in orbit)
    return ta_t

import pymap3d as pm
def eci_2_lla(r, t):
    # we = 7.29211510 * 10**-5 #rad/s
    # # https://celestrak.org/columns/v02n01/
    x,y,z = r*1000 #convert to meters from km 
    # lat = asin(z/RE+alt)

    # ## longitude
    # Tu = du/36525
    # theta_g0h = 24110.54841 + 8640184.812866*Tu + 0.093104*Tu**2 - (6.2*10**-6)*Tu**3
    # #θg(Δτ) = θg(0h) + ωe·Δτ
    # theta_gdT = theta_g0h + we*dT
    # #dT = UTC time of interest

    # long = atan2(y,x)

    #might come back to this eventually, for now just use the built in library...
    lat, lon, alt = pm.eci2geodetic(x, y, z, t)
    return lat, lon, alt

lat = []
lon = []
lat2 = []
lon2 = []
seed_lat = 5
seed_lon = 5
for t in range(0, total_time+1):
    slat, slon = satLLA_P(inclination*rpd, period/60, t/60)
    slat2, slon2 = satLLA_P(inclination*rpd, period/60, (t+0)/60)
    lat.append(slat/rpd + 0)
    lon.append(slon/rpd + 0)

    # lat2.append(slat2/rpd + seed_lat)
    # lon2.append(slon2/rpd + seed_lon)

# print(lon[0], lat[0])
# plt.scatter(lon, lat)
# # plt.scatter(lon2, lat2)
# plt.show()

print(circular_orbit(alt=100, i=80, raan=30, ta=30))