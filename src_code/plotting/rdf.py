from matplotlib import pyplot as plt
import numpy as np
import json


def plot_rdf(config_path: str, residue_selections: list):
    """
    Plots the Radial Distribution Function (RDF) from the
    provided data and saves the figure.
    Parameters:
    - config_path: The path to JSON file
    - residue_selections: A list containing the names of the two
    residue types for which to calculate the RDF.
    """
    with open(config_path, "r") as f:
        cfg = json.load(f)
    origin_path = cfg["output"]["npz_rdf"]
    data = np.load(origin_path)
    res_1 = residue_selections[0]
    res_2 = residue_selections[1]
    key_rdf = f"{res_1}_{res_2}_rdf"
    key_r = f"{res_1}_{res_2}_r"
    save_path = origin_path.replace("_rdf.npz", f"_{res_1}_{res_2}_rdf.png")
    if ((key_r not in data) or (key_rdf not in data)):
        raise KeyError(f"{key_rdf} or {key_r} or both not found in RDF NPZ.")
    g_r = data[key_rdf]
    r = data[key_r]
    plt.figure(figsize=(10, 5))
    plt.plot(r, g_r, label='RDF', color='#000080')
    plt.title('The Radial Distribution Function')
    plt.xlabel('Distance (r) [A]')
    plt.ylabel('g(r)')
    plt.xlim(left=0)
    plt.ylim(bottom=0)
    plt.grid(True)
    plt.savefig(save_path, dpi=300)
    plt.close()
