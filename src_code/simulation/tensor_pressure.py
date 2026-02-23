"""This is the script for calculation of stress tensor from virial theorem"""
import numpy as np
from src_code.utils.units import m, s, N


def find_stress_tensor(state, volume: float, masses):
    """
    Calculate the Cauchy stress tensor at the given moment
    volume: m^3
    masses: Nx1 array with kg
    """
    # The kinetic contribution to the stress tensor:
    # K = (1/V)*sum_N_particles(m_i * (v_i outer v_i))
    # v_i is Nx3 vector, outer means outer product.
    # =======================================================
    # The virial(potential) contribution to the stress tensor:
    # W = (-1/V)*sum_N_particles((r_i outer F_i))
    # r_i is Nx3 vector, outer means outer product.
    vels_m_s = state.getVelocities(asNumpy=True).value_in_unit(m/s)
    pos_m = state.getPositions(asNumpy=True).value_in_unit(m)
    forces_N = state.getForces(asNumpy=True).value_in_unit(N)
    mass_vel = masses[:, None] * vels_m_s
    kinetic_stress = np.dot(mass_vel.T, vels_m_s) / volume
    potential_stress = -np.dot(pos_m.T, forces_N) / volume
    return kinetic_stress + potential_stress
