"""The script for the calculation of ionic current"""
import numpy as np
from openmm import State


def find_ionic_current(state: State, charges: np.ndarray) -> np.ndarray:
    """
    Calculate the ionic current at the given moment
    Parameters:
    - state (State): The OpenMM State object containing the current state of
    the system, including positions, velocities, and forces.
    - charges (np.ndarray): The charges of the particles in
    the system (in proton charges).
    Returns:
    - np.ndarray: The ionic current of the system at the given moment
    (in  e*(m/s)).
    """
    # J(t) = sum(q_i * v_i) over N atoms
    # q_i is Nx1 array, v_i is Nx3 vector
    vels_m_s = state.getVelocities(asNumpy=True) * 1e3
    scaled_vels = charges[:, None] * vels_m_s
    J_ionic = np.sum(scaled_vels, axis=0)
    return J_ionic
