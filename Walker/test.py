import numpy as np
import pyvista as pv

def create_walker_constellation(i, T, P, F, semi_major_axis):
    """
    Creates a Walker constellation and returns a list of satellite positions.

    Args:
        i (float): Orbital inclination in degrees.
        T (int): Total number of satellites.
        P (int): Number of equally spaced orbital planes.
        F (int): Phasing parameter, which determines the relative phasing between satellites
                 in adjacent planes.
        semi_major_axis (float): The semi-major axis of the circular orbits.

    Returns:
        list: A list of 3D positions for each satellite.
    """
    if T % P != 0:
        raise ValueError("Total satellites (T) must be divisible by planes (P).")

    sats_per_plane = T // P
    positions = []

    # Calculate RAAN (Right Ascension of the Ascending Node) and true anomaly for each satellite
    for p in range(P):
        raan = (360.0 / P) * p

        for s in range(sats_per_plane):
            # Calculate true anomaly based on satellite number and phasing parameter
            true_anomaly = (360.0 / sats_per_plane) * s + (360.0 / T) * (F * p)

            # Convert to radians for trigonometric functions
            inc_rad = np.radians(i)
            raan_rad = np.radians(raan)
            ta_rad = np.radians(true_anomaly)

            # Calculate position in the orbital plane (using polar coordinates)
            x_prime = semi_major_axis * np.cos(ta_rad)
            y_prime = semi_major_axis * np.sin(ta_rad)
            z_prime = 0.0

            # Rotate the position to the inertial frame based on RAAN and inclination
            x = x_prime * np.cos(raan_rad) - y_prime * np.cos(inc_rad) * np.sin(raan_rad)
            y = x_prime * np.sin(raan_rad) + y_prime * np.cos(inc_rad) * np.cos(raan_rad)
            z = y_prime * np.sin(inc_rad)

            positions.append([x, y, z])

    return positions

def visualize_constellation(positions, semi_major_axis):
    """
    Visualizes the satellite constellation in 3D using PyVista.

    Args:
        positions (list): A list of 3D positions for each satellite.
        semi_major_axis (float): The semi-major axis of the circular orbits.
    """
    # Create the earth as a sphere
    earth = pv.Sphere(radius=semi_major_axis - 500, theta_resolution=60, phi_resolution=60)

    # Create the plotter and add the earth
    plotter = pv.Plotter()
    plotter.add_mesh(earth, color='blue', opacity=0.8)

    # Add each satellite position as a sphere
    for pos in positions:
        satellite = pv.Sphere(center=pos, radius=20)
        plotter.add_mesh(satellite, color='red')

    # Set up the camera and show the plot
    plotter.camera_position = 'iso'
    plotter.add_text("Walker Constellation", position='upper_left', font_size=12)
    plotter.show()


if __name__ == '__main__':
    # Define Walker constellation parameters (e.g., Galileo-like constellation)
    # Format: i:T/P/F
    inclination = 56.0  # degrees
    total_satellites = 24
    planes = 3
    phasing = 1
    # Note: For an accurate Galileo model, semi-major axis is ~29,599.8 km.
    # We use smaller, arbitrary values for clearer visualization.
    semi_major_axis_km = 1000.0  # kilometers

    # Create and visualize the constellation
    satellite_positions = create_walker_constellation(inclination, total_satellites, planes, phasing, semi_major_axis_km)
    visualize_constellation(satellite_positions, semi_major_axis_km)
