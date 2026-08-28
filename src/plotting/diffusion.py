from matplotlib import pyplot as plt
import numpy as np
import json


def plot_msd(config_path: str, select_residue: str) -> None:
    """
    Plot the Mean Squared Displacement (MSD) of
    a specified residue from simulation data.
    Parameters:
    - config_path: The path to JSON configuration file
    - select_residue: Name of the residue for which to plot the MSD
    """
    with open(config_path, "r") as f:
        cfg = json.load(f)
    origin_path = cfg["output"]["npz_msd"]
    save_path = origin_path.replace(".npz", f"_{select_residue}.png").replace("files", "plots")
    key = f"{select_residue}_msd"
    with np.load(origin_path) as data:
        if key not in data:
            raise KeyError(f"{select_residue} MSD not found in NPZ.")
        lag_times = data["lag_times"]
        msd_val = data[key]
    plt.figure(figsize=(10, 5))
    plt.plot(lag_times, msd_val, label='MSD', color='#000080')
    plt.title(f'The Mean Squared Displacement of {select_residue}')
    plt.xlabel('Time [ps]')
    plt.ylabel('MSD [A^2]')
    plt.xlim(left=0)
    plt.ylim(bottom=0)
    plt.grid(True)
    plt.savefig(save_path, dpi=300)
    plt.close()
