from src_code.preparation.molecule_init import MolPreparer
from src_code.preparation.packmol import PackMix
import json


def quick_init_pack(config_file: str) -> float:
	with open(config_file, "r") as f:
		data = json.load(f)
	for mol in data["molecules"]:
		m = MolPreparer(mol["smiles"], mol["mol_name"], mol["number"], mol["resname"])
		mol["pdb_path"] = m.construct_pdb()
		mol["sdf_path"] = m.construct_sdf()
	with open(config_file, "w") as f:
		json.dump(data, f, indent=4)
	packer = PackMix(config_file)
	packer.validate_system()
	box_len_guess = packer.write_input()
	packer.run_packmol()
	return box_len_guess


	
