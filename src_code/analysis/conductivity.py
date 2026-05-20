from src_code.utils.units import q_e, k_B
from scipy.integrate import cumulative_trapezoid as cumtpz
import numpy as np
from src_code.analysis.fft_autocorr import autocorr_fft
import json


def calc_ne_conductivity(
    config_path: str, ion_diffusions: dict,
    ion_counts: dict, ion_charges: dict,
) -> float:
    """
    Calculate the Ionic Conductivity via Nernst-Einstein method
    Parameters:
    - config_path(str): Path to the JSON configuration
    file containing simulation details.
    - ion_diffusions(dict): Dictionary of diffusion coefficients
    for each ion type (in m^2/s)
    - ion_counts(dict): Dictionary of number of ions for each ion type
    - ion_charges(dict): Dictionary of charges for each
    ion type (in proton charges)
    Returns:
    - ne_conductivity(float): Ionic conductivity in S/m
    """
    with open(config_path, "r") as f:
        config_data = json.load(f)
    temperature = config_data["simulation"]["temperature_K"]
    volume = config_data["preparation"]["equil_vol_nm3"] * 1e-27
    ne_sum = 0.0
    for ion_type in ion_diffusions:
        D_m2_s_i = ion_diffusions[ion_type]
        N_i = ion_counts[ion_type]
        z_i = ion_charges[ion_type]
        ne_sum += (D_m2_s_i * N_i * (z_i ** 2))
    ne_conductivity = ((q_e ** 2) / (k_B * volume * temperature)) * ne_sum
    return ne_conductivity


def calc_gk_conductivity(
    config_path: str, ionic_components: list,
    start_frame: int, end_frame: int,
):
    """
    Calculate Ionic current via Green-Kubo integration.
    Parameters:
    - config_path(str) Path to the JSON configuration file
    - ionic_components(list): List of strings specifying the
    ionic current components to analyse (e.g. ['J_x', 'J_y', 'J_z'])
    - start_frame(int): Starting frame index for analysis
    - end_frame(int): Ending frame index for analysis
    Returns:
    - running_cond: The running conductivity
    (in S/m)
    """
    with open(config_path, "r") as f:
        config_data = json.load(f)
    temperature = config_data["simulation"]["temperature_K"]
    volume = config_data["preparation"]["equil_vol_nm3"] * 1e-27
    curr_data = np.load(config_data["output"]["npz_cond"])
    dt_s = (curr_data["time"][1] - curr_data["time"][0]) * 1e-12
    acfs = {}
    for ionic_data in ionic_components:
        data_slice = curr_data[ionic_data][start_frame:end_frame]
        acfs[ionic_data.lower()] = autocorr_fft(data_slice)[0]
    total_acf = np.sum(list(acfs.values()), axis=0)
    integral = cumtpz(total_acf, dx=dt_s, initial=0)
    scaling = 1 / (3 * volume * temperature * k_B)
    running_cond = scaling * integral
    return running_cond


def calc_haven_ratio(sigma_ne: float, sigma_gk: float) -> float:
    """
    Calculate Haven's ratio as the ratio of Nernst-Einstein conductivity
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
