import numpy as np


def find_stress_tensor(
    vels_m_s: np.ndarray, forces_N: np.ndarray, pos_unwrapped_nm: np.ndarray,
    volume_m3: float, masses_kg: np.ndarray,
) -> np.ndarray:
    """
    Calculate the Cauchy stress tensor at the given moment
    Parameters:
    - vels_m_s: The velocities of the particles
    in the system (in m/s)
    - forces_N: The forces on the particles
    in the system (in Newtons)
    - pos_unwrapped_nm: The unwrapped positions of the
    particles in the system (in nanometers)
    - volume_m3: The volume of the simulation box (in cubic meters)
    - masses_kg: The masses of the particles in the syst (in kg)
    Returns:
    - np.ndarray: The Cauchy stress tensor of the system at
    the given moment (in Pascals)
    """
    # The kinetic contribution to the stress tensor:
    # K = (1/V)*sum_N_particles(m_i * (v_i outer v_i))
    # v_i is Nx3 vector, outer means outer product.
    # =======================================================
    # The virial(potential) contribution to the stress tensor:
    # W = (1/V)*sum_N_particles((r_i outer F_i))
    # r_i is Nx3 vector, outer means outer product.
    total_mass = np.sum(masses_kg)
    centre_of_mass_nm = np.sum(pos_unwrapped_nm * masses_kg[:, None], axis=0) / total_mass
    pos_m = (pos_unwrapped_nm - centre_of_mass_nm) * 1e-9
    kinetic_stress = ((masses_kg[:, None] * vels_m_s).T @ vels_m_s) / volume_m3
    potential_stress = (pos_m.T @ forces_N) / volume_m3
    return kinetic_stress + potential_stress
