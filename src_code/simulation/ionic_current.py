"""The script for the calculation of ionic current"""
import numpy as np


def find_ionic_current(
    velocities: np.ndarray, charges: np.ndarray
) -> np.ndarray:
    """
    Calculate the ionic current at the given moment
    Parameters:
    - velocities (np.ndarray): The velocities of the particles in the system
    (in m/s).
    - charges (np.ndarray): The charges of the particles in
    the system (in Coulombs).
    Returns:
    - np.ndarray: The ionic current of the system at the given moment
    (in  C*(m/s)).
    """
    # J(t) = sum(q_i * v_i) over N atoms
    # q_i is Nx1 array, v_i is Nx3 vector
    scaled_vels = charges[:, None] * velocities
    J_ionic = np.sum(scaled_vels, axis=0)
    return J_ionic
