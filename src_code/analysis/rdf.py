"""This script contains functions to analyse RDF data."""
import json
import numpy as np
from pathlib import Path
import MDAnalysis as mda
from MDAnalysis.analysis.rdf import InterRDF
from MDAnalysis.core.groups import AtomGroup
from scipy.integrate import cumulative_trapezoid as cumtrapz
from src_code.utils.vol_csv import append_to_csv


def calc_rdf_and_cn(
    config_path: str, residue_selections: list, find_coord_num=False
):
    """
    Calculate the radial distribution function (RDF) and coordination number
    (CN) between two sets of residues in the system.
    Parameters:
    - config_path (str): The path to the JSON configuration file containing
    simulation details.
    - residue_selections (list): A list containing the names of the two
    residue types for which to calculate the RDF.
    - find_coord_num (bool): Whether to calculate the coordination
    number of 1st shell.
    Returns:
    - tuple: A tuple containing the radial distances and the RDF values.
    """
    with open(config_path, "r") as f:
        config_data = json.load(f)
    volume_A3 = config_data["preparation"]["equil_vol_nm3"] * 1e3
    max_range = np.floor((volume_A3 ** (1/3)) / 2)  # in Angstroms
    univ = mda.Universe(
        config_data["mixture_path"], config_data["output"]["nvt_dcd"]
    )
    res_1 = residue_selections[0]
    res_2 = residue_selections[1]
    select_1: AtomGroup = univ.select_atoms(f"resname {res_1}")
    select_2: AtomGroup = univ.select_atoms(f"resname {res_2}")
    inter_rdf = InterRDF(
        select_1, select_2, nbins=int(np.round(max_range / 0.1)),
        range=(0.0, max_range)
    )
    inter_rdf.run()
    r = inter_rdf.results.bins
    g_r = inter_rdf.results.rdf
    coord_num = None
    if find_coord_num:
        num_mols_2 = select_2.n_residues
        rho = (num_mols_2) / volume_A3
        coord_num = cumtrapz(
            (4 * np.pi * (r ** 2) * rho * g_r), x=r,
            initial=0
        )
        targer_coord_num = f"{res_1}_coord_num"
        append_to_csv(
            config_data["output"]["an_csv"],
            targer_coord_num, coord_num
        )
    existing = {}
    rdf_path = config_data["output"]["npz_rdf"]
    if Path(rdf_path).is_file():
        with np.load(rdf_path) as f:
            existing = dict(f)
    existing[f"{res_1}_{res_2}_rdf"] = g_r
    existing[f"{res_1}_{res_2}_r"] = r
    np.savez(rdf_path, **existing)
