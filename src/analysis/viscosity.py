import numpy as np
from src.utils.units import k_B
from scipy.integrate import cumulative_trapezoid as cumtpz
from src.analysis.fft_autocorr import autocorr_fft
from src.utils.vol_csv import append_to_csv
import json


def calc_gk_viscosity(
    config_path: str, stress_components: list,
) -> None:
    """
    Calculate the Green-Kubo viscosity (Pa*s) by integrating the
    autocorrelation function of the stress tensor components.
    Parameters:
    - config_path: The path to JSON configuration file
    - stress_components: List of strings specifying the stress tensor
    components to analyse (e.g. ['P_xy', 'P_xz', 'P_yz'])
    """
    with open(config_path, "r") as f:
        config_data = json.load(f)
    volume_m3 = config_data["preparation"]["equil_vol_nm3"] * 1e-27
    if volume_m3 <= 0:
        raise ValueError(
            "Equilibrated volume is 0. Please run the simulation phase before analysis"
        )
    temperature = config_data["simulation"]["temperature_K"]
    dt_ps = config_data["simulation"]["dt_ps"]
    data_freq = config_data["simulation"]["data_freq"]
    acfs = {}
    times = None
    with np.load(config_data["output"]["npz_stress_raw"]) as stress_data:
        for comp in stress_components:
            acf_norm, times = autocorr_fft(
                stress_data[comp], dt_ps, data_freq
            )
            acfs[comp] = acf_norm
    np.savez(
        config_data["output"]["npz_acf_visco"],
        times=times,
        **{f"acf_{k}": v for k, v in acfs.items()}
    )
    mean_acf = np.mean(list(acfs.values()), axis=0)
    integral = cumtpz(mean_acf, dx=(dt_ps * data_freq * 1e-12), initial=0)
    scaling = volume_m3 / (k_B * temperature)
    running_visco = scaling * integral
    np.savez(
        config_data["output"]["npz_visco"],
        running_eta=running_visco,
        times=times
    )


def find_viscosity(
    config_path: str, start_frac: float, end_frac: float
) -> None:
    """
    Calculate the final Green-Kubo viscosity (Pa*s) by
    averaging the running viscosity over a specified fraction.
    Parameters:
    - config_path: The path to JSON configuration file
    - start_frac: Fraction of the simulation time to start averaging (between 0 and 1)
    - end_frac: Fraction of the simulation time to end averaging (between 0 and 1)
    """
    with open(config_path, "r") as f:
        config_data = json.load(f)
    with np.load(config_data["output"]["npz_visco"]) as visco_data:
        running_eta = visco_data["running_eta"]
    start_idx = int(len(running_eta) * start_frac)
    end_idx = int(len(running_eta) * end_frac)
    final_eta = float(np.mean(running_eta[start_idx:end_idx]))
    append_to_csv(
        config_data["output"]["an_csv"], "gk_viscosity_Pa_s", final_eta
    )
