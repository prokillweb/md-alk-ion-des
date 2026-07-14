import pandas as pd
import numpy as np
import json
from pathlib import Path


def calc_vol_nm3(csv_path: str, config_path: str) -> float:
    """
    Calculate the average volume in nm^3 from the NPT simulation data
    Parameters:
    - csv_path: The path to the CSV file containing the
    - config_path: The path to the JSON configuration file
    NPT simulation data
    Returns:
    - mean_vol_nm3: The average volume in nm^3
    """
    npt_data = pd.read_csv(csv_path, usecols=['Box Volume (nm^3)'])
    volumes_nm3 = npt_data.tail(int(len(npt_data) * 0.25)).to_numpy()
    mean_vol_nm3 = np.mean(volumes_nm3)
    with open(config_path, "r") as f:
        config_data = json.load(f)
    config_data["preparation"]["equil_vol_nm3"] = mean_vol_nm3
    with open(config_path, "w") as f:
        json.dump(config_data, f, indent=4)
    return mean_vol_nm3


def append_to_csv(csv_path: str, property_name: str, value: float):
    """
    Append data to a CSV file
    Parameters:
    - csv_path: The path to the CSV file
    - property_name: The name of property to save in CSV
    - value: The value of the provided property
    """
    path = Path(csv_path)
    if path.is_file():
        existing_df = pd.read_csv(csv_path)
        if not (existing_df['property'] == property_name).any():
            data = {
                "property": [property_name],
                "value": [value]
            }
            df_new = pd.DataFrame(data)
            df_new.to_csv(path, mode="a", index=False, header=False)
    else:
        data = {
            "property": [property_name],
            "value": [value]
        }
        df_new = pd.DataFrame(data)
        df_new.to_csv(path, mode="a", index=False, header=True)


def load_csv_scalar(an_csv: str, property_name: str) -> float:
    """
    Load data from CSV analysis file
    Parameters:
    - an_csv: The CSV path to analysis file
    - property_name: The desired property to obtain
    Returns:
    - float: The value of the desired property
    """
    df = pd.read_csv(an_csv)
    row = df[df["property"] == property_name]
    if row.empty:
        raise ValueError(
            f"{property_name} not found in {an_csv}, run the required analysis"
        )
    return float(row["value"].iloc[-1])
