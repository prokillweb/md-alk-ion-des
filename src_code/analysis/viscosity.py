import numpy as np
from src_code.utils.units import k_B
from scipy.integrate import cumulative_trapezoid as cumtpz
from src_code.analysis.fft_autocorr import autocorr_fft
import json
from src_code.utils.vol_csv import append_to_csv


def calc_gk_viscosity(
    config_path: str, stress_components: list, start_frac: float, end_frac: float
) -> None:
    """
    Calculate shear viscosity (Pa*s) via Green-Kubo integration.
    Parameters:
    - config_path (str): Path to the JSON configuration
    file containing simulation details.
    - stress_components (list): List of strings specifying the
    stress tensor components to analyze (e.g., ['P_xy', 'P_xz', 'P_yz'])
    - start_frac: float: Fraction of the lag times
    to start the linear fit (between 0 and 1).
    - end_frac: float: Fraction of the lag times
    to end the linear fit (between 0 and 1).
    """
    with open(config_path, "r") as f:
        config_data = json.load(f)
    volume_m3 = config_data["preparation"]["equil_vol_nm3"] * 1e-27
    temperature = config_data["simulation"]["temperature_K"]
    stress_data = np.load(config_data["output"]["npz_stress_raw"])
    dt_ps = (stress_data["time"][1] - stress_data["time"][0])
    data_freq = config_data["simulation"]["data_freq"]
    acfs = {}
    n_frames = len(stress_data[stress_components[0]])
    start_idx = int(n_frames * start_frac)
    end_idx = int(n_frames * end_frac)
    for comp in stress_components:
        data_slice = stress_data[comp][start_idx:end_idx]
        acf_norm, times = autocorr_fft(
            data_slice, dt_ps, data_freq
        )
        acfs[comp] = acf_norm
    np.savez(
        config_data["output"]["npz_acf_visco"],
        times=times,
        **{f"acf_{k}": v for k, v in acfs.items()}
    )
    mean_acf = np.mean(list(acfs.values()), axis=0)
    integral = cumtpz(mean_acf, dx=(dt_ps * 1e-12), initial=0)
    scaling = volume_m3 / (k_B * temperature)
    running_visco = scaling * integral
    np.savez(
        config_data["output"]["npz_visco"],
        running_eta=running_visco,
        times=times
    )
    append_to_csv(
        config_data["output"]["an_csv"],
        "gk_viscosity_Pa_s", float(running_visco[-1])
    )
