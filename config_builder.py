from src.utils.validator import check_schema
from argparse import ArgumentParser
from locales import langs_dict
from pathlib import Path
import json
import re
langs_parser = ArgumentParser(add_help=False)
langs_parser.add_argument(
    "--lang", choices=["en", "kk"], default="en"
)
lang_args, _ = langs_parser.parse_known_args()
t = langs_dict[lang_args.lang]["builder"]
N = int(input(t["question"]))
components = []
for i in range(N):
    print("-" * 75)
    smiles = input(f"{t['smiles']} {i + 1}/{N}: ")
    num = int(input(f"{t['number']} {i + 1}/{N}: "))
    charge = int(input(f"{t['charge']} {i + 1}/{N}: "))
    name = input(f"{t['name']} {i + 1}/{N}: ")
    residue = input(f"{t['resname']} {i + 1}/{N}: ")
    mol_data = {
        "smiles": smiles, "mol_name": name, "number": num, "resname": residue,
        "pdb_path": "", "sdf_path": "", "charge": charge
    }
    components.append(mol_data)
if check_schema(compos=components, check_pdb_sdf=False):
    print(f"{'-' * 20}{t['feedback']} {'-' * 20}")
    mode = "dry"
    prefix = "metal"
    for mol in components:
        if mol["smiles"].upper() == "O" and mol["number"] != 0:
            mode = "wet"
        if mol["charge"] == 1 and mol["number"] != 0:
            match_pref = re.search(r"\[([A-Za-z]+)[^\]]*\]", mol["smiles"])
            if match_pref:
                prefix = match_pref.group(1).lower()
            else:
                prefix = mol["mol_name"]
    solvent = input(t['solvent']).lower()
    system_name = f"{prefix}_{solvent}_{mode}"
    json_file = {
        "system_name": system_name,
        "mixture_path": f"data/mix/{system_name}.pdb",
        "molecules": components,
        "simulation": {
            "temperature_K": 298.15, "pressure_bar": 1.0, "dt_ps": 0.002,
            "friction_inv_ps": 1.0,  "data_freq": 10,
            "npt_steps": 1000000, "nvt_steps": 25000000,
        },
        "preparation": {
            "guess_vol_nm3": 0,
            "equil_vol_nm3": 0
        },
        "output": {
            "npt_csv": f"results/{solvent}/{mode}/files/{prefix}_npt.csv",
            "nvt_dcd": f"results/{solvent}/{mode}/files/{prefix}_nvt.dcd",
            "npz_msd": f"results/{solvent}/{mode}/files/{prefix}_msd.npz",
            "npz_rdf": f"results/{solvent}/{mode}/files/{prefix}_rdf.npz",
            "npz_stress_raw": f"results/{solvent}/{mode}/files/{prefix}_stress.npz",
            "npz_curr_raw": f"results/{solvent}/{mode}/files/{prefix}_curr.npz",
            "npz_visco": f"results/{solvent}/{mode}/files/{prefix}_visco.npz",
            "npz_conduc": f"results/{solvent}/{mode}/files/{prefix}_conduc.npz",
            "npz_acf_visco": f"results/{solvent}/{mode}/files/{prefix}_acf_visco.npz",
            "npz_acf_conduc": f"results/{solvent}/{mode}/files/{prefix}_acf_conduc.npz",
            "an_csv": f"results/{solvent}/{mode}/files/{prefix}_analysis.csv",
            "nvt_chk": f"results/{solvent}/{mode}/files/{prefix}_chk.chk"
        }
    }
    config_path = f"mixtures/{solvent}/{mode}/{prefix}_config.json"
    path_config = Path(config_path)
    path_config.parent.mkdir(parents=True, exist_ok=True)
    path_config.touch(exist_ok=True)
    with open(config_path, "w") as f:
        json.dump(json_file, f, indent=4)
