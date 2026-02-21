"""This is the script for calculation of stress tensor from virial theorem"""
import numpy as np
from src_code.utils.units import m, s, N


def find_stress_tensor(state, volume: float, masses):
    """
    Calculate the Cauchy stress tensor at the given moment
    volume: m^3
    masses: ndarray with kg
    """
    # The kinetic contribution to the stress tensor:
    # K = (1/V)*sum_N_particles(m_i * (v_i outer v_i))
    # v_i is 3x1 or 1x3 vector, outer means outer product.
    # =======================================================
    # The virial(potential) contribution to the stress tensor:
    # K = (-1/V)*sum_N_particles((r_i outer F_i))
    # r_i is 3x1 or 1x3 vector, outer means outer product.
    num_particles = len(masses)
    vels_m_s = state.getVelocities(asNumpy=True).value_in_unit(m/s)
    pos_m = state.getPositions(asNumpy=True).value_in_unit(m)
    forces_N = state.getForces(asNumpy=True).value_in_unit(N)
    kinetic_stress = np.zeros((3, 3))
    potential_stress = np.zeros((3, 3))
    for i in range(num_particles):
        k_i = masses[i] * np.outer(vels_m_s[i], vels_m_s[i])
        w_i = np.outer(pos_m[i], forces_N[i])
        kinetic_stress += k_i
        potential_stress += w_i
    kinetic_stress = kinetic_stress / volume
    potential_stress = -potential_stress / volume
    return kinetic_stress + potential_stress
