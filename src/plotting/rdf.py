from matplotlib import pyplot as plt
import numpy as np
import json


def plot_rdf(config_path: str, residue_selections: list):
    """
    Plots the Radial Distribution Function (RDF) from the
    provided data and saves the figure
    Parameters:
    - config_path: The path to JSON file
    - residue_selections: A list containing the names of the two
    residue types for which to calculate the RDF
    """
    with open(config_path, "r") as f:
        cfg = json.load(f)
    origin_path = cfg["output"]["npz_rdf"]
    res_1_spec = residue_selections[0]
    res_2_spec = residue_selections[1]
    if isinstance(res_1_spec, (list, tuple)):
        res_1 = res_1_spec[0]
        atoms_1 = res_1_spec[1:]
        atom_1 = "_".join(atoms_1)
    else:
        res_1, atom_1 = res_1_spec, None
    if isinstance(res_2_spec, (list, tuple)):
        res_2 = res_2_spec[0]
        atoms_2 = res_2_spec[1:]
        atom_2 = "_".join(atoms_2)
    else:
        res_2, atom_2 = res_2_spec, None
    name_1 = f"{res_1}_{atom_1}" if atom_1 else res_1
    name_2 = f"{res_2}_{atom_2}" if atom_2 else res_2
    key_rdf = f"{name_1}_{name_2}_rdf"
    key_r = f"{name_1}_{name_2}_r"
    save_path = origin_path.replace(".npz", f"_{name_1}_{name_2}.png").replace("files", "plots")
    with np.load(origin_path) as data:
        if ((key_r not in data) or (key_rdf not in data)):
            raise KeyError(f"{key_rdf} or {key_r} or both not found in RDF NPZ.")
        g_r = data[key_rdf]
        r = data[key_r]
    plt.figure(figsize=(10, 5))
    plt.plot(r, g_r, label='RDF', color='#000080')
    plt.title(f'The Radial Distribution Function of {name_1}--{name_2}')
    plt.xlabel('Distance (r) [A]')
    plt.ylabel('g(r)')
    plt.xlim(left=0)
    plt.ylim(bottom=0)
    plt.grid(True)
    plt.savefig(save_path, dpi=300)
    plt.close()
