import json
from src.preparation.molecule_init import MolPreparer
from src.preparation.packmol import PackMix


def quick_init_pack(
    config_file: str, active_config: str, prep_number: int
) -> None:
    """
    Initialise a molecular system using MolPreparer and
    PackMix based on the configuration file
    Parameters:
    - config_file: The path to JSON configuration file
    - active_config: The path to the active JSON file
    - prep_number: The preparation count for random seed in packmol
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
    packer = PackMix(
        config_name=active_config, prep_count=prep_number, tolerance=2.5
    )
    packer.validate_system()
    box_len_guess = packer.write_input()
    packer.run_packmol()
    with open(active_config, "r") as f:
        active_data = json.load(f)
    active_data["preparation"]["guess_vol_nm3"] = (box_len_guess / 10) ** 3
    with open(active_config, "w") as f:
        json.dump(active_data, f, indent=4)
