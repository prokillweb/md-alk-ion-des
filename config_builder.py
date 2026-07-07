from src_code.utils.validator import check_schema
from pathlib import Path
import json
import re
N = int(input("Enter the number of unique components: "))
components = []
for i in range(N):
    print("-" * 50)
    smiles = input(
        f"The SMILES string for component (str) {i + 1}/{N}: "
    )
    num = int(
        input(f"The number of species for component (int) {i + 1}/{N}: ")
    )
    charge = int(
        input(f"The charge (proton units) for component (int) {i + 1}/{N}: ")
    )
    name = input(
        f"The molecule name for component (str){i + 1}/{N}: "
    )
    residue = input(
        f"Unique resname for component (str) {i + 1}/{N}: "
    )
    mol_data = {
        "smiles": smiles, "mol_name": name, "number": num, "resname": residue,
        "pdb_path": "", "sdf_path": "", "charge": charge
    }
    components.append(mol_data)
if check_schema(compos=components, check_pdb_sdf=False):
    print(f"{'-' * 20} Molecules are valid! {'-' * 20}")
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
    solvent = input("Enter the solvent name: ").lower()
    system_name = f"{prefix}_{solvent}_{mode}"
    json_file = {
        "system_name": system_name,
        "mixture_path": f"data/mix/{system_name}.pdb",
        "molecules": components,
        "simulation": {
            "temperature_K": 298.15, "pressure_bar": 1.0, "dt_ps": 0.002,
            "friction_inv_ps": 1.0,  "data_freq": 100,
            "npt_steps": 1000000, "nvt_steps": 10000000,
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
