import json
import numpy as np
from matplotlib import pyplot as plt


def plot_gk_conductivity(config_path: str) -> None:
    """
    Plot the running Green-Kubo conductivity (electrolytic)
    Parameters:
    - config_path: The path to JSON configuration file
    """
    with open(config_path, "r") as f:
        cfg = json.load(f)
    origin_path = cfg["output"]["npz_conduc"]
    save_path = origin_path.replace(".npz", ".png").replace("files", "plots")
    with np.load(origin_path) as data:
        time = data["times"]
        running_sigma = data["running_sigma"]
    plt.figure(figsize=(10, 5))
    plt.plot(
        time, running_sigma, color='#000080',
        label='Electrolytic Conductivity'
    )
    plt.title('The running conductivity')
    plt.xlabel('Time [ps]')
    plt.ylabel('Conductivity [S/m]')
    plt.grid(True)
    plt.savefig(save_path, dpi=300)
    plt.close()
