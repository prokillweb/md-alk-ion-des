"""Plotting function for viscosity analysis"""
import json
import numpy as np
from matplotlib import pyplot as plt


def plot_gk_viscosity(config_path: str):
    """
    Plots the running Green-Kubo shear viscosity
    Parameters:
    - config_path: The path to JSON file
    """
    with open(config_path, "r") as f:
        cfg = json.load(f)
    origin_path = cfg["output"]["npz_visco"]
    save_path = origin_path.replace(".npz", ".png")
    data = np.load(origin_path)
    time = data["times"]
    running_eta = data["running_eta"]
    plt.figure(figsize=(10, 5))
    plt.plot(
        time, running_eta, color='#000080',
        label='Shear Viscosity'
    )
    plt.title('The running viscosity')
    plt.xlabel('Time [ps]')
    plt.ylabel('Viscosity [Pa*s]')
    plt.grid(True)
    plt.savefig(save_path, dpi=300)
    plt.close()
