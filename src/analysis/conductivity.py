from src.utils.units import q_e, k_B
from scipy.integrate import cumulative_trapezoid as cumtpz
import numpy as np
from src.analysis.fft_autocorr import autocorr_fft
import json
from src.utils.vol_csv import append_to_csv


def calc_ne_conductivity(
    config_path: str, ion_diffusions: dict,
    ion_counts: dict, ion_charges: dict,
) -> None:
    """
    Calculate the Ionic conductivity (S/m) via Nernst-Einstein method
    Parameters:
    - config_path: Path to the JSON configuration
    file containing simulation details
    - ion_diffusions: Dictionary of diffusion coefficients
    for each ion type (in m^2/s)
    - ion_counts: Dictionary of number of ions for each ion type
    - ion_charges: Dictionary of charges for each
    ion type (in proton charges)
    """
    with open(config_path, "r") as f:
        config_data = json.load(f)
    temperature = config_data["simulation"]["temperature_K"]
    volume = config_data["preparation"]["equil_vol_nm3"] * 1e-27
    if volume <= 0:
        raise ValueError(
            "Equilibrated volume is 0. Please run the simulation phase before analysis"
        )
    ne_sum = 0.0
    for ion_type in ion_diffusions:
        D_m2_s_i = ion_diffusions[ion_type]
        N_i = ion_counts[ion_type]
        z_i = ion_charges[ion_type]
        ne_sum += (D_m2_s_i * N_i * (z_i ** 2))
    ne_conductivity = ((q_e ** 2) / (k_B * volume * temperature)) * ne_sum
    append_to_csv(
        config_data["output"]["an_csv"],
        "ne_conductivity_S_m", ne_conductivity
    )


def calc_gk_conductivity(
    config_path: str, ionic_components: list,
) -> None:
    """
    Calculate Ionic conductivity (S/m) via Green-Kubo integration
    Parameters:
    - config_path: Path to the JSON configuration file
    - ionic_components: List of strings specifying the
    ionic current components to analyse (e.g. ['J_x', 'J_y', 'J_z'])
    """
    with open(config_path, "r") as f:
        config_data = json.load(f)
    temperature = config_data["simulation"]["temperature_K"]
    volume = config_data["preparation"]["equil_vol_nm3"] * 1e-27
    if volume <= 0:
        raise ValueError(
            "Equilibrated volume is 0. Please run the simulation phase before analysis"
        )
    dt_ps = config_data["simulation"]["dt_ps"]
    data_freq = config_data["simulation"]["data_freq"]
    acfs = {}
    times = None
    with np.load(config_data["output"]["npz_curr_raw"]) as curr_data:
        for ionic_data in ionic_components:
            acf_norm, times = autocorr_fft(
                curr_data[ionic_data], dt_ps, data_freq
            )
            acfs[ionic_data] = acf_norm
    np.savez(
        config_data["output"]["npz_acf_conduc"],
        times=times,
        **{f"acf_{k}": v for k, v in acfs.items()}
    )
    total_acf = np.sum(list(acfs.values()), axis=0)
    integral = cumtpz(total_acf, dx=(dt_ps * 1e-12), initial=0)
    scaling = 1 / (3 * volume * temperature * k_B)
    running_cond = scaling * integral
    np.savez(
        config_data["output"]["npz_conduc"],
        running_sigma=running_cond,
        times=times
    )


def find_conductivity(
    config_path: str, start_frac: float, end_frac: float
) -> None:
    with open(config_path, "r") as f:
        config_data = json.load(f)
    with np.load(config_data["output"]["npz_conduc"]) as conduc_data:
        running_sigma = conduc_data["running_sigma"]
    start_idx = int(len(running_sigma) * start_frac)
    end_idx = int(len(running_sigma) * end_frac)
    final_sigma = float(np.mean(running_sigma[start_idx:end_idx]))
    append_to_csv(
        config_data["output"]["an_csv"], "gk_conductivity_S_m", final_sigma
    )


def calc_haven_ratio(
    config_path: str, sigma_ne: float, sigma_gk: float
) -> float:
    """
    Calculate Haven's ratio as the ratio of Nernst-Einstein conductivity
    to Green-Kubo conductivity
    Parameters:
    - config_path: Path to the JSON configuration file
    - sigma_ne: Nernst-Einstein conductivity in S/m
    - sigma_gk: Green-Kubo conductivity in S/m
    Returns:
    - haven_ratio: The Haven ratio (dimensionless)
    Interpretation:
    - haven_ratio = 1: Ideal behaviour, no ion-ion correlations
    - haven_ratio > 1: Ions tend to move in clusters and decrease conductivity
    """
    with open(config_path, "r") as f:
        config_data = json.load(f)
    if sigma_gk == 0:
        raise ValueError("Green-Kubo conductivity cannot be zero.")
    haven_ratio = sigma_ne / sigma_gk
    append_to_csv(config_data["output"]["an_csv"], "haven_ratio", haven_ratio)
