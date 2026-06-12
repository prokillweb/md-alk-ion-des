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
    Calculate the Mean Squared Displacement (MSD) for a given residue.
    Parameters:
    - config_path: str: Path to the JSON
    configuration file containing simulation details.
    - select_residue: str: Name of the residue for which to calculate MSD.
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
    num_frames = MSD.n_frames
    dt = config_data["simulation"]["dt_ps"]
    lag_times = np.arange(num_frames) * dt
    npz_path = config_data["output"]["npz_msd"]
    np.savez(npz_path, msd=msd_val, lag_times=lag_times)


def calc_diffusion(
    config_path: str, select_residue: str, start_frac: float, end_frac: float
) -> dict:
    """
    Calculate the self-diffusion coefficient
    for a given residue using the MSD values.
    Parameters:
    - config_path: str: Path to the JSON
    configuration file containing simulation details.
    - select_residue: str: Name of the residue for
    which to calculate diffusion.
    - start_frac: float: Fraction of the lag times
    to start the linear fit (between 0 and 1).
    - end_frac: float: Fraction of the lag times
    to end the linear fit (between 0 and 1).
    Returns:
    - dict: A dictionary containing the calculated diffusion
    coefficient in m^2/s and the R-squared value of the linear fit.
    """
    with open(config_path, "r") as f:
        config_data = json.load(f)
    npz_msd_path = config_data["output"]["npz_msd"]
    if not Path(npz_msd_path).is_file():
        calc_msd(config_path, select_residue)
    data_msd = np.load(npz_msd_path)
    msd_values, lag_times = data_msd["msd"], data_msd["lag_times"]
    start_idx = int(len(lag_times) * start_frac)
    end_idx = int(len(lag_times) * end_frac)
    linear_model = linregress(
        lag_times[start_idx:end_idx],
        msd_values[start_idx:end_idx]
    )
    slope = linear_model.slope
    r_squared = (linear_model.rvalue)**2
    D_A2_ps = slope / 6
    D_m2_s = D_A2_ps * 1e-8
    result_data = {
        "property": ["diffusion_m2_s"],
        "value": [D_m2_s]
    }
    append_to_csv(config_data["output"]["an_csv"], result_data)
    return {
        'D_m2_s': D_m2_s,
        'R2': r_squared,
    }
