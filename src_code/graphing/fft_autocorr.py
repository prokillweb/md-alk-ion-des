"""Plotting functions for autocorrelation function analysis"""
from matplotlib import pyplot as plt


def plot_autocorr(data, save_path: str):
    """
    Plots the autocorrelation function (ACF) from the
    provided data and saves the figure.
    Parameters:
    - data (tuple): The data to be plotted,
    expected to contain 'ACF' and 'time' values.
    - save_path (str): The path where the generated figure will be saved.
    """
    time = data[1]
    acf = data[0]
    plt.figure(figsize=(10, 5))
    plt.plot(time, acf, label='ACF', color='blue')
    plt.title('The Autocorrelation Function')
    plt.xlabel('Time [ps]')
    plt.ylabel('ACF [A.U.]')
    plt.grid(True)
    plt.savefig(f"{save_path}.png", dpi=300)
    plt.close()
