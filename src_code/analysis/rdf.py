"""This script contains functions to analyse RDF data."""
import MDAnalysis as mda
from MDAnalysis.analysis.rdf import InterRDF
from src_code.utils.plot_and_vol import plot_data
from scipy.integrate import cumulative_trapezoid as cumtrapz
import math


def calc_rdf_and_cn(
    topology_path: str, source_path: str,
    temperature: float, volume_nm3: float,
    residue_selections: list, plot_rdf=False,
    find_coord_num=False
):
    """
    Calculate the radial distribution function (RDF) and coordination number
    (CN) between two sets of residues in a molecular dynamics simulation.
    Parameters:
    - topology_path (str): The path to the topology file.
    - source_path (str): The path to the trajectory file.
    - temperature (float): The temperature of the simulation (in Kelvin).
    - volume_nm3 (float): The volume of the simulation box (in nm^3).
    - residue_selections (list): A list containing the names of the two
    residue types for which to calculate the RDF.
    - plot_rdf (bool): Whether to plot the RDF.
    - find_coord_num (bool): Whether to calculate the coordination
    number of 1st shell.
    Returns:
    - tuple: A tuple containing the radial distances and the RDF values.
    """
    max_range = math.floor(((volume_nm3 ** (1/3)) / 2) * 10)  # in Angstroms
    univ = mda.Universe(topology_path, source_path)
    select_1 = univ.select_atoms(f"resname {residue_selections[0]}")
    select_2 = univ.select_atoms(f"resname {residue_selections[1]}")
    inter_rdf = InterRDF(
        select_1, select_2, nbins=int(max_range / 0.1),
        range=(0.0, max_range)
    )
    inter_rdf.run()
    r = inter_rdf.results.bins
    g_r = inter_rdf.results.rdf
    coord_num = None
    if find_coord_num:
        volume_A3 = volume_nm3 * 1e3  # convert nm^3 to A^3
        rho = (len(select_2)) / volume_A3
        dr = r[1] - r[0]
        coord_num = cumtrapz(
            (4*math.pi * (r ** 2) * rho * g_r), dx=dr,
            initial=0
        )
    if plot_rdf:
        plot_data(
            r, g_r, 'distance r', 'RDF g(r)',
            'The radial distrubution function g(r)'
        )
    return r, g_r, coord_num
