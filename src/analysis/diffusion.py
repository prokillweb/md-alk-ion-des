import MDAnalysis as mda
import MDAnalysis.analysis.msd as msd
from MDAnalysis.transformations import NoJump
from scipy.stats import linregress
from scipy.signal import savgol_filter
import json
import numpy as np
from numpy.lib.stride_tricks import as_strided
from src.utils.vol_csv import append_to_csv
from pathlib import Path


def calc_msd(config_path: str, select_residue: str) -> None:
    """
    Calculate the Mean Squared Displacement (MSD) for a given residue
    Parameters:
    - config_path: Path to the JSON
    configuration file containing simulation details
    - select_residue: Name of the residue for which to calculate MSD
    """
    with open(config_path, "r") as f:
        config_data = json.load(f)
    univ = mda.Universe(
        config_data["mixture_path"], config_data["output"]["nvt_dcd"]
    )
    univ.trajectory.add_transformations(NoJump())
    chosen = univ.select_atoms(f"resname {select_residue}")
    MSD = msd.EinsteinMSD(chosen)
    MSD.run()
    msd_val = MSD.results.timeseries
    num_steps = config_data["simulation"]["nvt_steps"]
    dt = config_data["simulation"]["dt_ps"]
    lag_times = np.linspace(0, (num_steps - 1) * dt, num=len(msd_val))
    npz_path = config_data["output"]["npz_msd"]
    existing = {}
    if Path(npz_path).is_file():
        with np.load(npz_path) as f:
            existing = dict(f)
    existing[f"{select_residue}_msd"] = msd_val
    existing["lag_times"] = lag_times
    np.savez(npz_path, **existing)


def calc_diffusion(
    config_path: str, select_residue: str, poly_ord: int = 2
) -> None:
    """
    Calculate the self-diffusion coefficient
    for a given residue using the MSD values
    Parameters:
    - config_path: Path to the JSON
    configuration file containing simulation details
    - select_residue: Name of the residue for
    which to calculate diffusion
    - poly_ord: The highest order of polynomial to fit
    """
    with open(config_path, "r") as f:
        config_data = json.load(f)
    npz_msd_path = config_data["output"]["npz_msd"]
    if not Path(npz_msd_path).is_file():
        calc_msd(config_path, select_residue)
    with np.load(npz_msd_path) as data_msd:
        msd_values = data_msd[f"{select_residue}_msd"]
        lag_times = data_msd["lag_times"]
    valid = (lag_times > 0) & (msd_values > 0)
    msd_clean = msd_values[valid]
    lag_clean = lag_times[valid]
    ln_msd = np.log(msd_clean)
    ln_lag = np.log(lag_clean)
    win_len = min(51, len(msd_clean) - (1 if len(msd_clean) % 2 == 0 else 0))
    ln_msd_smooth = savgol_filter(
        x=ln_msd, window_length=win_len, polyorder=poly_ord
    )
    alpha_smooth = np.gradient(ln_msd_smooth, ln_lag)
    plateau_len = 100
    num_windows = len(alpha_smooth) - plateau_len + 1
    if num_windows <= 0:
        raise ValueError(
            f"Dataset is too short! It needs at least {plateau_len} frames long."
        )
    shape = (num_windows, plateau_len)
    strides = (alpha_smooth.strides, alpha_smooth.strides)
    alpha_windows = as_strided(alpha_smooth, shape=shape, strides=strides)
    window_means = alpha_windows.mean(axis=1)
    best_start_idx = np.argmin(np.abs(window_means - 1.0))
    best_end_idx = best_start_idx + plateau_len
    linear_model = linregress(
        lag_clean[best_start_idx:best_end_idx],
        msd_clean[best_start_idx:best_end_idx]
    )
    slope = linear_model.slope
    D_A2_ps = slope / 6
    D_m2_s = D_A2_ps * 1e-8
    target_diff = f"{select_residue.upper()}_diffusion_m2_s"
    append_to_csv(config_data["output"]["an_csv"], target_diff, D_m2_s)
    print(f"{'=' * 5} The automated diffusion for {select_residue.upper()} {'=' * 5}")
    print(f"The selected window: {lag_clean[best_start_idx]:.1f} - {lag_clean[best_end_idx]:.1f} ps")
    print(f"The alpha exponent = {window_means[best_start_idx]:.3f}")
    print(f"R^2 fit quality = {linear_model.rvalue**2}")
