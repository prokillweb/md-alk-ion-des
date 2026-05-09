import matplotlib.pyplot as plt
import pandas as pd
import numpy as np


def plot_data(
    x, y, x_label: str, y_label: str, title: str, colour='b', label=None
):
    """
    Plot the given data using Matplotlib.
    Parameters:
    - x (list): The x-axis data points.
    - y (list): The y-axis data points.
    - x_label (str): The label for the x-axis.
    - y_label (str): The label for the y-axis.
    - title (str): The title for the plot.
    - colour (str): The color for the plot line.
    - label (str): The label for the legend.
    """
    plt.figure(figsize=(10, 5))
    plt.plot(x, y, color=colour, linewidth=1.5, label=label)
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.title(title)
    plt.grid(True)
    if label:
        plt.legend()
    plt.show()
    plt.close()


def calc_vol_nm3(csv_path: str):
    """
    Calculate the average volume in nm^3 from the NPT simulation data.
    Parameters:
    - csv_path (str): The path to the CSV file containing the
    NPT simulation data.
    Returns:
    - mean_vol_nm3 (float): The average volume in nm^3.
    """
    npt_data = pd.read_csv(csv_path, usecols=['Box Volume (nm^3)'])
    volumes_nm3 = npt_data.tail(int(int(len(npt_data)) * 0.25)).to_numpy()
    mean_vol_nm3 = np.mean(volumes_nm3)
    return mean_vol_nm3
