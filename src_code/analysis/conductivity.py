from src_code.utils.units import q_e, k_B
from scipy.integrate import cumulative_trapezoid as cumtpz
import numpy as np
from src_code.analysis.fft_autocorr import autocorr_fft


def calc_ne_conductivity(
    ion_diffusions: dict, ion_counts: dict, ion_charges: dict,
    temperature: float, volume: float
) -> float:
    """
    Calculates the Ionic Conductivity via Nernst-Einstein method
    Parameters:
    - ion_diffusions(dict): Dictionary of diffusion coefficients
    for each ion type (in m^2/s)
    - ion_counts(dict): Dictionary of number of ions for each ion type
    - ion_charges(dict): Dictionary of charges for each ion type
    - temperature(float): Temperature in Kelvin
    - volume(float): Volume in m^3
    Returns:
    - ne_conductivity(float): Ionic conductivity in S/m
    """
    ne_sum = 0.0
    for ion_type in ion_diffusions:
        D_m2_s_i = ion_diffusions[ion_type]
        N_i = ion_counts[ion_type]
        z_i = ion_charges[ion_type]
        ne_sum += (D_m2_s_i * N_i * (z_i ** 2))
    ne_conductivity = ((q_e ** 2) / (k_B * volume * temperature)) * ne_sum
    return ne_conductivity


def calc_gk_conductivity(
    source_path: str, start_frame: int, end_frame: int, dt: float,
    temperature: float, volume: float, ionic_components: list
):
    """
    Calculates Shear Viscosity via Green-Kubo integration.
    Parameters:
    - source_path: Path to the trajectory file (e.g., .npz)
    - start_frame: Starting frame index for analysis
    - end_frame: Ending frame index for analysis
    - dt: Time interval between frames in picoseconds
    - temperature: Temperature of the system in Kelvin
    - volume: Volume of the simulation box in cubic meters
    - ionic_components: List of tuples specifying the ionic current components
    to analyze (e.g., plain list of strings such as ['J_x', 'J_y', 'J_z'])
    Returns:
    - running_cond: The running conductivity as a function of time
    (in Siemens per meter)
    """
    if ionic_components is None:
        ionic_components = ['J_x', 'J_y', 'J_z']
    curr_data = np.load(source_path)
    acfs = {}
    for ionic_data in ionic_components:
        data_slice = curr_data[ionic_data][start_frame:end_frame]
        acfs[ionic_data.lower()] = autocorr_fft(data_slice)
    mean_acf = np.mean(list(acfs.values()), axis=0) * (q_e ** 2)
    dt_s = dt * 1e-12
    integral = cumtpz(mean_acf, dx=dt_s, initial=0)
    scaling = 1 / (3 * volume * temperature * k_B)
    running_cond = scaling * integral
    return running_cond


def calc_haven_ratio(sigma_ne: float, sigma_gk: float) -> float:
    """
    Calculates Haven's ratio as the ratio of Nernst-Einstein conductivity
    to Green-Kubo conductivity.
    Parameters:
    - sigma_ne (float): Nernst-Einstein conductivity in S/m
    - sigma_gk (float): Green-Kubo conductivity in S/m
    Returns:
    - haven_ratio (float): The Haven ratio (dimensionless)
    Interpretation:
    - haven_ratio = 1: Ideal behaviour, no ion-ion correlations
    - haven_ratio > 1: Ions tend to move in clusters and decrease conductivity
    """
    if sigma_gk == 0:
        raise ValueError("Green-Kubo conductivity cannot be zero.")
    haven_ratio = sigma_ne / sigma_gk
    return haven_ratio
