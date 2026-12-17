import numpy as np
from math import *
rpd = pi/180
def coe2rv(a,e,i,raan,theta, mu=398600.4415):
    """Enter a numpy array of classical orbital elements a, e, i, raan, aop, theta (theta is true anomaly).
    All angles must be in radians. You can enter a 2 dimensional array,
    where each row is a different COE set."""
    # The array must be 2 dimensional

    # Set flag to convert to 2d and then back to one dimension later
    # requires_conversion = coe.ndim == 1

    # if requires_conversion:
    #     coe = np.array([coe])

    # # Extract each orbital element from the array
    # a = coe[:, 0]  # Semi-major axis
    # e = coe[:, 1]  # Eccentricity
    # i = coe[:, 2]  # Inclination
    # raan = coe[:, 3]  # Right ascenscion of the ascending node
    # aop = coe[:, 4]  # Argument of periapsis
    # theta = coe[:, 5]  # True anomaly
    a = a+6378
    i=i*rpd 
    raan=raan*rpd
    theta=theta*rpd

    h = np.sqrt(mu * a)  # Specific angular momentum

    rpmag = h**2 / (mu)  # Magnitude of position vector
    rp = np.array([np.cos(theta), np.sin(theta), 0])
    rp = rp * rpmag # Position vector in perifocal frame

    vpmag = mu / h  # Magnitude of velocity vector
    vp = np.array([-np.sin(theta), e + np.cos(theta),0])
    vp = vp * vpmag # Velocity vector in perifocal frame

    # CHANGES START HERE

    # # For the following cases,
    # # If the orbit is both circular (e = 0) and equatorial (i = 0),
    # # only true anomaly is needed to describe position
    # QpX = np.repeat(np.identity(3)[np.newaxis, :, :], len(i), axis=0)

    # # If the orbit is equatorial but not circular, a single angle
    # # replaces both the right ascension and argument of
    # # perigee
    # Eq_Ind = np.where((e != 0) & (i == 0))
    # QpX[Eq_Ind] = np.matmul(R3(aop[Eq_Ind]), R1(i[Eq_Ind]))

    # If the orbit is circular but not equatorial, a single angle
    # replaces the argument of perigee and true anomaly
    # Circ_Ind = np.where((e == 0) & (i != 0))
    # QpX[Circ_Ind] = np.matmul(R1(i[Circ_Ind]), R3(raan[Circ_Ind]))

    QpX = np.matmul(R1(i), R3(raan))

    # # If the orbit is neither circular or equatorial, all angle remain useful
    # Gen_Ind = np.where((e != 0) & (i != 0))
    # QpX[Gen_Ind] = np.matmul(np.matmul(R3(aop[Gen_Ind]), R1(i[Gen_Ind])), R3(raan[Gen_Ind]))

    # # CHANGES END HERE

    # Transpose for matrix multiplication
    QXp = np.transpose(QpX, (0, 2, 1))

    # Adjust vectors to correct dimensions for matrix multiplication
    # rp = rp[:, :, np.newaxis]
    # vp = vp[:, :, np.newaxis]

    # Rotate state vector into ECI frame
    r = np.matmul(QXp, rp)
    v = np.matmul(QXp, vp)

    # # Reshape state vectors into rows
    # r = r.reshape(theta.size, 3)
    # v = v.reshape(theta.size, 3)

    # # if initial 1d array, convert back
    # if requires_conversion:
    #     r = r[0]
    #     v = v[0]

    return r, v

# Rotation matrix about x axis
def R1(phi):
    """Enter an array of rotation angles in radians"""
    # The input must be a two dimensional array
    if np.isscalar(phi):
        phi = np.array([phi])

    if phi.ndim == 1:
        phi = np.array([phi])

    dcm = np.zeros([phi.size, 3, 3])
    dcm[:, 0, 0] = np.ones(phi.size)
    dcm[:, 1, 1] = np.cos(phi)
    dcm[:, 2, 2] = np.cos(phi)
    dcm[:, 1, 2] = np.sin(phi)
    dcm[:, 2, 1] = -np.sin(phi)

    return dcm


# Rotation matrix about y axis
def R2(phi):
    """Enter an array of rotation angles in radians"""
    # The input must be a two dimensional array
    if np.isscalar(phi):
        phi = np.array([phi])

    if phi.ndim == 1:
        phi = np.array([phi])

    dcm = np.zeros([phi.size, 3, 3])
    dcm[:, 1, 1] = np.ones(phi.size)
    dcm[:, 0, 0] = np.cos(phi)
    dcm[:, 2, 2] = np.cos(phi)
    dcm[:, 2, 0] = np.sin(phi)
    dcm[:, 0, 2] = -np.sin(phi)

    return dcm


# Rotation matrix about z axis
def R3(phi):
    """Enter an array of rotation angles in radians"""
    # The input must be a two dimensional array
    if np.isscalar(phi):
        phi = np.array([phi])

    if phi.ndim == 1:
        phi = np.array([phi])

    dcm = np.zeros([phi.size, 3, 3])
    dcm[:, 2, 2] = np.ones(phi.size)
    dcm[:, 0, 0] = np.cos(phi)
    dcm[:, 1, 1] = np.cos(phi)
    dcm[:, 0, 1] = np.sin(phi)
    dcm[:, 1, 0] = -np.sin(phi)

    return dcm

print(coe2rv(a=100,e=0,i=80,raan=30,theta=30, mu=398600.4415))