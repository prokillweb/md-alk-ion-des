"""The script for the calculation of stress tensor from virial theorem"""
import numpy as np
from src_code.utils.units import N_A
from openmm import State


def find_stress_tensor(
    state: State, pos_unwrapped_nm: np.ndarray,
    volume_m3: float, masses_kg: np.ndarray
) -> np.ndarray:
    """
    Calculate the Cauchy stress tensor at the given moment
    Parameters:
    - state (State): The OpenMM State object containing the current state
    of the system, including positions, velocities, and forces.
    - pos_unwrapped_nm (np.ndarray): The unwrapped positions of the
    particles in the system (in nanometers).
    - volume_m3 (float): The volume of the simulation box (in cubic meters).
    - masses_kg (np.ndarray): The masses of the particles in the syst (in kg).
    Returns:
    - np.ndarray: The Cauchy stress tensor of the system at
    the given moment (in Pascals).
    """
    # The kinetic contribution to the stress tensor:
    # K = (1/V)*sum_N_particles(m_i * (v_i outer v_i))
    # v_i is Nx3 vector, outer means outer product.
    # =======================================================
    # The virial(potential) contribution to the stress tensor:
    # W = (-1/V)*sum_N_particles((r_i outer F_i))
    # r_i is Nx3 vector, outer means outer product.
    vels_m_s = state.getVelocities(asNumpy=True) * 1e3
    pos_m = (pos_unwrapped_nm - np.mean(pos_unwrapped_nm, axis=0)) * 1e-9
    forces_N = state.getForces(asNumpy=True) * (1e12 / N_A)
    mass_vel = masses_kg[:, None] * vels_m_s
    kinetic_stress = np.dot(mass_vel.T, vels_m_s) / volume_m3
    potential_stress = np.dot(pos_m.T, forces_N) / volume_m3
    return kinetic_stress + potential_stress
