from argparse import Namespace
from pathlib import Path
import json


param_sim_types = {
    "npt_steps": (int, ), "nvt_steps": (int, ), "data_freq": (int, ),
    "temperature_K": (int, float), "pressure_bar": (int, float),
    "friction_inv_ps": (int, float), "dt_ps": (int, float),
}


def retr_sim_and_out_data(config_path: str) -> tuple:
    """
    Retrieve the simulation and output data from a
    given JSON configuration file
    Parameters:
    - config_path: The path to the JSON configuration file
    containing the simulation and output data
    Returns:
    - tuple: A tuple containing the simulation data and
    output data as dictionaries
    """
    with open(config_path, "r") as f:
        data = json.load(f)
    data_sim = data["simulation"]
    temp_K = data_sim["temperature_K"]
    pres_bar = data_sim["pressure_bar"]
    npt_steps = data_sim["npt_steps"]
    nvt_steps = data_sim["nvt_steps"]
    data_freq = data_sim["data_freq"]
    for key, allowed_types in param_sim_types.items():
        current_val = data_sim[key]
        if type(current_val) not in allowed_types:
            raise TypeError(f"'{key}' must be one of {allowed_types}.")
        if current_val < 0:
            raise ValueError(f"'{key}' can not be negative")
    if npt_steps % data_freq != 0 or nvt_steps % data_freq != 0:
        raise ValueError("The number of frames must be integer.")
    data_out = data["output"]
    for key in data_out:
        out_path = Path(data_out[key])
        step = npt_steps if "_npt" in data_out[key] else nvt_steps
        suffix = f"_{int(temp_K)}K_{int(pres_bar)}bar_{step / 1e6}M"
        new_filename = f"{out_path.with_suffix('').name}{suffix}{out_path.suffix}"
        data_out[key] = str(out_path.parent / new_filename)
    with open(config_path, "w") as f:
        json.dump(data, f, indent=4)
    return data["simulation"], data["output"]


def parse_rdf_pair(rdf_pair_cli: Namespace):
    """
    Parse CLI input such as ['LIT', 'TFS:O1:O2:O3:O4']
    into ['LIT', ('TFS', 'O1', 'O2', 'O3', 'O4')]
    Parameters:
    - rdf_pair_cli: the CLI input to parse
    Returns:
    - list: Parsed expression
    """
    if not rdf_pair_cli or len(rdf_pair_cli) != 2:
        raise ValueError("RDF requires --rdf_pair <SEL1> <SEL2>")
    return [
        tuple(s.split(":")) if ":" in s else s
        for s in rdf_pair_cli
    ]


def get_relative_dir(config_path: str) -> Path:
    """
    Resolves the {des}/{mode} directory structure
    Parameters:
    - config_path: The path to the JSON file
    Returns:
    - Path: resolved {des}/{mode}
    """
    path = Path(config_path).resolve()
    parts = path.parts
    mix_idx = parts.index("mixtures")
    return Path(*parts[mix_idx + 1: mix_idx + 3])
