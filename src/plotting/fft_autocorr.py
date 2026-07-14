from matplotlib import pyplot as plt
from typing import Literal
import numpy as np
import json


def plot_autocorr(
    config_path: str, mode: Literal["viscosity", "conductivity"]
):
    """
    Plots the autocorrelation function (ACF) from the
    provided data and saves the figure
    Parameters:
    - config_path: The path to JSON file
    - mode: The switch; must be 'viscosity' (stress tensor ACF)
    or 'conductivity' (ionic current ACF)
    """
    valid_modes = {"viscosity", "conductivity"}
    if mode not in valid_modes:
        raise ValueError(f"Invalid mode '{mode}'. Choose from {valid_modes}.")
    with open(config_path, "r") as f:
        cfg = json.load(f)
    plt.figure(figsize=(10, 5))
    if mode == "viscosity":
        origin_path = cfg["output"]["npz_acf_visco"]
        title_text = "The ACF of a stress tensor"
        y_label = "ACF [Pa^2]"
        func_combination = np.mean
        text_combination = "The Mean (Average) ACF"
    elif mode == "conductivity":
        origin_path = cfg["output"]["npz_acf_conduc"]
        title_text = "The ACF of an ionic current"
        y_label = "ACF [A^2 * m^2]"
        func_combination = np.sum
        text_combination = "The Total (Sum) ACF"
    with np.load(origin_path) as data:
        time = data["times"]
        acf_keys = [k for k in data.files if k.startswith("acf_")]
        acf_components = {key: data[key] for key in acf_keys}
    colours = ["#008000", "#ff2c2c", "#ffa500"]
    for i, key in enumerate(acf_keys):
        component_name = key.replace("acf_", "")
        plt.plot(
            time,
            acf_components[key],
            linestyle="--",
            linewidth=1.3,
            alpha=0.5,
            color=colours[i % len(colours)],
            label=f"Component: {component_name}"
        )
    acf_combination = func_combination(list(acf_components.values()), axis=0)
    plt.plot(
        time,
        acf_combination,
        color="#000080",
        linewidth=2.5,
        label=text_combination
    )
    save_path = origin_path.replace(".npz", ".png").replace("files", "plots")
    plt.title(title_text)
    plt.ylabel(y_label)
    plt.xlabel("Time [ps]")
    plt.grid(True, alpha=0.7)
    plt.legend(loc="upper right", fontsize="small")
    plt.savefig(save_path, dpi=300)
    plt.close()
