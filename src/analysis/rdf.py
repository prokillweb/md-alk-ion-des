import json
import numpy as np
from pathlib import Path
import MDAnalysis as mda
from MDAnalysis.analysis.rdf import InterRDF
from MDAnalysis.core.groups import AtomGroup
from scipy.integrate import cumulative_trapezoid as cumtrapz
from src.utils.vol_csv import append_to_csv
from scipy.signal import find_peaks, savgol_filter


def calc_rdf_and_cn(
    config_path: str, residue_selections: list, find_coord_num=False
):
    """
    Calculate the radial distribution function (RDF) and coordination number
    (CN) between two sets of residues in the system
    Parameters:
    - config_path: The path to the JSON configuration file containing
    simulation details
    - residue_selections: A list containing the names of the two
    residue types for which to calculate the RDF
    - find_coord_num: Whether to calculate the coordination
    number of 1st shell
    Returns:
    - tuple: A tuple containing the radial distances and the RDF values
    """
    with open(config_path, "r") as f:
        config_data = json.load(f)
    volume_A3 = config_data["preparation"]["equil_vol_nm3"] * 1e3
    if volume_A3 <= 0:
        raise ValueError(
            "Equilibrated volume is 0. Please run the simulation phase before analysis"
        )
    max_range = np.floor((volume_A3 ** (1/3)) / 2)  # in Angstroms
    univ = mda.Universe(
        config_data["mixture_path"], config_data["output"]["nvt_dcd"]
    )
    res_1_spec = residue_selections[0]
    res_2_spec = residue_selections[1]
    if isinstance(res_1_spec, (list, tuple)):
        res_1 = res_1_spec[0]
        atoms_1 = res_1_spec[1:]
        atoms_str_1 = " ".join(atoms_1)
        sel_str_1 = f"resname {res_1} and name {atoms_str_1}"
        atom_1 = "_".join(atoms_1)
    else:
        res_1, atom_1 = res_1_spec, None
        sel_str_1 = f"resname {res_1}"
    if isinstance(res_2_spec, (list, tuple)):
        res_2 = res_2_spec[0]
        atoms_2 = res_2_spec[1:]
        atoms_str_2 = " ".join(atoms_2)
        sel_str_2 = f"resname {res_2} and name {atoms_str_2}"
        atom_2 = "_".join(atoms_2)
    else:
        res_2, atom_2 = res_2_spec, None
        sel_str_2 = f"resname {res_2}"
    select_1: AtomGroup = univ.select_atoms(sel_str_1)
    select_2: AtomGroup = univ.select_atoms(sel_str_2)
    name_1 = f"{res_1}_{atom_1}" if atom_1 else res_1
    name_2 = f"{res_2}_{atom_2}" if atom_2 else res_2
    n_bins = int(np.round(max_range / 0.1))
    inter_rdf = InterRDF(
        select_1, select_2, nbins=n_bins,
        range=(0.0, max_range)
    )
    inter_rdf.run()
    r = inter_rdf.results.bins
    g_r = inter_rdf.results.rdf
    coord_num = None
    if find_coord_num:
        num_mols_2 = select_2.n_atoms
        rho = (num_mols_2) / volume_A3
        window = min(11, n_bins - (n_bins % 2 == 0))
        g_r_smooth = savgol_filter(g_r, window_length=window, polyorder=2)
        inv_g_r = -g_r_smooth
        minima_idx, _ = find_peaks(inv_g_r)
        peaks_idx, _ = find_peaks(g_r_smooth)
        if len(minima_idx) > 0 and len(peaks_idx) > 0:
            first_peak = peaks_idx[0]
            valid_min = minima_idx[minima_idx > first_peak]
            if len(valid_min) > 0:
                first_shell_idx = valid_min[0]
                r_cutoff = r[first_shell_idx]
                coord_num = cumtrapz(
                    (4 * np.pi * (r ** 2) * rho * g_r), x=r,
                    initial=0
                )
                final_coord_num = coord_num[first_shell_idx]
                target_coord_num = f"{name_1}_{name_2}_coord_num"
                target_r_cutoff = f"{name_1}_{name_2}_cutoff_A"
                append_to_csv(
                    config_data["output"]["an_csv"],
                    target_coord_num, final_coord_num
                )
                append_to_csv(
                    config_data["output"]["an_csv"],
                    target_r_cutoff, r_cutoff
                )
    existing = {}
    rdf_path = config_data["output"]["npz_rdf"]
    if Path(rdf_path).is_file():
        with np.load(rdf_path) as f:
            existing = dict(f)
    existing[f"{name_1}_{name_2}_rdf"] = g_r
    existing[f"{name_1}_{name_2}_r"] = r
    np.savez(rdf_path, **existing)
