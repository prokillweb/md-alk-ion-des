from src_code.preparation.molecule_init import MolPreparer
from src_code.preparation.packmol import PackMix
from argparse import Namespace
import json


def quick_init_pack(config_file: str, active_config: str) -> None:
    """
    Quickly initialise a molecular system using  MolPreparer and
    PackMix based on a given configuration file
    Parameters:
    - config_file: The path to the JSON configuration file
    containing molecule information and packing parameters
    """
    with open(config_file, "r") as f:
        data = json.load(f)
    for mol in data["molecules"]:
        m = MolPreparer(
            mol["smiles"], mol["mol_name"], mol["number"], mol["resname"]
        )
        mol["pdb_path"] = m.construct_pdb()
        mol["sdf_path"] = m.construct_sdf()
    with open(active_config, "w") as f:
        json.dump(data, f, indent=4)
    packer = PackMix(active_config, tolerance=3.0)
    packer.validate_system()
    box_len_guess = packer.write_input()
    packer.run_packmol()
    with open(active_config, "r") as f:
        active_data = json.load(f)
    active_data["preparation"]["guess_vol_nm3"] = (box_len_guess / 10) ** 3
    with open(active_config, "w") as f:
        json.dump(active_data, f, indent=4)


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
    return data["simulation"], data["output"]


def parse_rdf_pair(rdf_pair_cli: Namespace):
    """
    Parse CLI input such as ['LIT', 'TFS:O1:O2:O3:O4']
    into ['LIT', ('TFS', 'O1', 'O2', 'O3', 'O4')]
    Parameters:
    --rdf_pair_cli: the CLI input to parse
    Returns:
    -- list: Parsed expression
    """
    if not rdf_pair_cli or len(rdf_pair_cli) != 2:
        raise ValueError("RDF requires --rdf_pair <SEL1> <SEL2>")
    return [
        tuple(s.split(":")) if ":" in s else s
        for s in rdf_pair_cli
    ]
