import MDAnalysis as mda
import MDAnalysis.analysis.msd as msd
from MDAnalysis.transformations import NoJump
from scipy.stats import linregress
import json
import numpy as np
from src_code.utils.vol_csv import append_to_csv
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
    config_path: str, select_residue: str, start_frac: float, end_frac: float
) -> None:
    """
    Calculate the self-diffusion coefficient
    for a given residue using the MSD values
    Parameters:
    - config_path: Path to the JSON
    configuration file containing simulation details
    - select_residue: Name of the residue for
    which to calculate diffusion
    - start_frac: Fraction of the lag times
    to start the linear fit (between 0 and 1)
    - end_frac: Fraction of the lag times
    to end the linear fit (between 0 and 1)
    """
    with open(config_path, "r") as f:
        config_data = json.load(f)
    npz_msd_path = config_data["output"]["npz_msd"]
    if not Path(npz_msd_path).is_file():
        calc_msd(config_path, select_residue)
    data_msd = np.load(npz_msd_path)
    msd_values, lag_times = data_msd[f"{select_residue}_msd"], data_msd["lag_times"]
    start_idx = int(len(lag_times) * start_frac)
    end_idx = int(len(lag_times) * end_frac)
    linear_model = linregress(
        lag_times[start_idx:end_idx],
        msd_values[start_idx:end_idx]
    )
    slope = linear_model.slope
    D_A2_ps = slope / 6
    D_m2_s = D_A2_ps * 1e-8
    target_diff = f"{select_residue.upper()}_diffusion_m2_s"
    append_to_csv(config_data["output"]["an_csv"], target_diff, D_m2_s)
