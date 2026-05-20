import numpy as np
from src_code.utils.units import k_B
from scipy.integrate import cumulative_trapezoid as cumtpz
from src_code.analysis.fft_autocorr import autocorr_fft
import json


def calc_gk_viscosity(
    config_path: str, stress_components: list, start_frame: int, end_frame: int
):
    """
    Calculate shear viscosity via Green-Kubo integration.
    Parameters:
    - config_path (str): Path to the JSON configuration
    file containing simulation details.
    - stress_components (list): List of strings specifying the
    stress tensor components to analyze (e.g., ['P_xy', 'P_xz', 'P_yz'])
    - start_frame (int): Starting frame index for analysis
    - end_frame (int): Ending frame index for analysis
    Returns:
    - running_visco: The running viscosity
    (in Pascal*seconds)
    """
    with open(config_path, "r") as f:
        config_data = json.load(f)
    volume_m3 = config_data["preparation"]["equil_vol_nm3"] * 1e-27
    temperature = config_data["simulation"]["temperature_K"]
    stress_data = np.load(config_data["output"]["npz_visco"])
    dt_s = (stress_data["time"][1] - stress_data["time"][0]) * 1e-12
    acfs = {}
    for comp in stress_components:
        data_slice = stress_data[comp][start_frame:end_frame]
        acfs[comp.lower()] = autocorr_fft(data_slice)[0]
    mean_acf = np.mean(list(acfs.values()), axis=0)
    integral = cumtpz(mean_acf, dx=dt_s, initial=0)
    scaling = volume_m3 / (k_B * temperature)
    running_visco = scaling * integral
    return running_visco
