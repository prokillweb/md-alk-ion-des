from src_code.preparation.molecule_init import MolPreparer
from src_code.preparation.packmol import PackMix
import json


def quick_init_pack(config_file: str) -> str:
    """
    Quickly initialise a molecular system using  MolPreparer and
    PackMix based on a given configuration file.
    Parameters:
    - config_file (str): The path to the JSON configuration file
    containing molecule information and packing parameters.
    Returns:
    - config_file (str): The path to the JSON configuration
    file after processing.
    """
    with open(config_file, "r") as f:
        data = json.load(f)
    for mol in data["molecules"]:
        m = MolPreparer(
            mol["smiles"], mol["mol_name"], mol["number"], mol["resname"]
        )
        mol["pdb_path"] = m.construct_pdb()
        mol["sdf_path"] = m.construct_sdf()
    with open(config_file, "w") as f:
        json.dump(data, f, indent=4)
    packer = PackMix(config_file, tolerance=3.0)
    packer.validate_system()
    box_len_guess = packer.write_input()
    packer.run_packmol()
    with open(config_file, "r") as f:
        data = json.load(f)
    data["preparation"]["guess_vol_nm3"] = (box_len_guess / 10) ** 3
    with open(config_file, "w") as f:
        json.dump(data, f, indent=4)
    return config_file


def retr_sim_and_out_data(config_path: str) -> tuple:
    """	Retrieve the simulation and output data from a
    given JSON configuration file.
    Parameters:
    - config_path (str): The path to the JSON configuration file
    containing the simulation and output data.
    Returns:
    - tuple: A tuple containing the simulation data and
    output data as dictionaries.
    """
    with open(config_path, "r") as f:
        data = json.load(f)
    return data["simulation"], data["output"]
