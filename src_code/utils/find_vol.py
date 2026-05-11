import pandas as pd
import numpy as np
import json


def calc_vol_nm3(csv_path: str, config_path: str):
    """
    Calculate the average volume in nm^3 from the NPT simulation data.
    Parameters:
    - csv_path (str): The path to the CSV file containing the
    - config_path (str): The path to the JSON configuration file
    NPT simulation data.
    Returns:
    - mean_vol_nm3 (float): The average volume in nm^3.
    """
    npt_data = pd.read_csv(csv_path, usecols=['Box Volume (nm^3)'])
    volumes_nm3 = npt_data.tail(int(int(len(npt_data)) * 0.25)).to_numpy()
    mean_vol_nm3 = np.mean(volumes_nm3)
    with open(config_path, "r") as f:
        config_data = json.load(f)
    config_data["preparation"]["equil_vol_nm3"] = mean_vol_nm3
    with open(config_path, "w") as f:
        json.dump(config_data, f, indent=4)
    return mean_vol_nm3
