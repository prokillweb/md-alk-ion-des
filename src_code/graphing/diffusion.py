"""Plotting functions for diffusion analysis"""
from matplotlib import pyplot as plt


def plot_msd(data, save_path: str):
    """
    Plots the Mean Squared Displacement (MSD) from
    the provided data and saves the figure.
    Parameters:
    - data (tuple): The data to be plotted,
    expected to contain 'MSD' and 'time' values.
    - save_path (str): The path where the generated figure will be saved.
    """
    time = data[0]
    msd = data[1]
    plt.figure(figsize=(10, 5))
    plt.plot(time, msd, label='MSD', color='blue')
    plt.title('Mean Squared Displacement')
    plt.xlabel('Time [ps]')
    plt.ylabel('MSD [Å²]')
    plt.grid(True)
    plt.savefig(f"{save_path}.png", dpi=300)
    plt.close()
