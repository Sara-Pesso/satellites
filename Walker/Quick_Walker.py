import numpy as np
import pyvista as pv

def create_walker(i,T,P,F,semi_major_axis):
    """
    Creates a Walker constellation and returns each satellites positions

    args:
    i (float): inclination (degs)
    T (int): total number of satellites
    P (int): number of orbital planes
    F (int): phasing parameter (phasing between adjacent frames)
    semi_major_axis (float): the semi-major axis of the circular orbits

    returns:
    list: 3D positions of each satellite
    """

    if T%P != 0:
        raise ValueError("Total satellites (T) must be evenly divisible by number of planes (P)")
    
    sats_per_plane = T//P
    positions = []

    # Calculate RAAN
    for p in range(P):
        raan = 360.0*p/P

        for s in range(sats_per_plane):
            true_anomaly = 360.0*s/sats_per_plane + 360.0*F*p/T

            # convert to radians
            i_r = np.radians(i)
            raan_r = np.radians(raan)
            ta_r = np.radians(true_anomaly)

            # calculate position in orbital plane
            x_prime = semi_major_axis*np.cos(ta_r)
            y_prime = semi_major_axis*np.sin(ta_r)
            z_prime = 0.0

            # Rotate the position to inertial frame 
            x = x_prime*np.cos(raan_r) - y_prime*np.cos(i_r)*np.sin(raan_r)
            y = x_prime*np.sin(raan_r) - y_prime*np.cos(i_r)*np.cos(raan_r)
            z = y_prime*np.sin(i_r)

            positions.append([x,y,z])

    return positions

def walker_visualization(positions, semi_major_axis):
    """
    3D visualization w/ pyvista
    
    args:
        positions (list): x,y,z for each satellite

    """
    earth = pv.Sphere(radius=semi_major_axis-500, theta_resolution=60, phi_resolution=60)
    plotter = pv.Plotter()
    plotter.add_mesh(earth, color='blue', opacity=0.8)

    for p in positions:
        satellite = pv.Sphere(center=p, radius=20)
        plotter.add_mesh(satellite, color='red')

    plotter.camera_position = 'iso'
    plotter.add_text("Walker", position='upper_left', font_size=12)
    plotter.show()


if __name__ == '__main__':
    inclination = 56.0
    total_satellites = 24
    planes = 3
    phasing = 1
    semi_major_axis_km = 1000.0
    satellite_positions = create_walker(inclination, total_satellites, planes, phasing, semi_major_axis_km)
    walker_visualization(satellite_positions,semi_major_axis_km)


# Sources:
# https://math.stackexchange.com/questions/1057115/angular-velocity-around-ellipse 
# https://www.youtube.com/watch?v=nQ9ENxoHrDQ&t=1s
# https://blogs.esa.int/orion/2013/06/11/why-does-it-take-so-long-to-rendezvous-with-the-iss/
# https://www.youtube.com/watch?v=ZiLxfVevkI8&t=164s