from src_code.preparation.molecule_init import Molec
from src_code.preparation.packmol import PackMix
import json


def quick_init_pack(config_file: str):
	with open(config_file, "r") as f:
		data = json.load(f)
	for mol in data["molecules"]:
		m = Molec(mol["smiles"], mol["pdb"], mol["number"], mol["resname"])
		mol["path"] = m.construct_pdb()
	with open(config_file, "w") as f:
		json.dump(data, f, indent=4)
	packer = PackMix(config_file)
	packer.validate_system()
	packer.write_input()
	packer.run_packmol()


	
