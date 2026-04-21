"""The script for initialisation of OpenFF/OpenMM system"""
from openff.toolkit import ForceField, Molecule, Topology
from openff.interchange import Interchange
from src_code.utils.validator import check_schema
from src_code.utils.units import nm
from openmm.app import PDBFile
import numpy as np
import json


def initialise_system(config_path: str, box_len: float, force_field: str):
    """Construct OpenMM system based on composition, forcefield and box_len(A)
    Parameters:
    config_path (str): The path to the JSON configuration file containing the system information.
    box_len (float): The length of the simulation box (in Angstroms).
    force_field (str): The path to the force field file (in SMIRNOFF format) to be used for the simulation.
    Returns:
    positions_np (np.ndarray): The initial positions of the system particles (in nm).
    interchange (Interchange): The OpenFF Interchange object containing the system and force field information
    """
    with open(config_path, "r") as f:
        data = json.load(f)
    if check_schema(data["molecules"], data["mixture_path"], force_field):
        uniques = []
        for mol_data in data["molecules"]:
            sdf_mol = Molecule.from_file(mol_data["sdf_path"], 
                                         allow_undefined_stereo=True)
            sdf_mol.name = mol_data["resname"]
            uniques.append(sdf_mol)
        mix_pdb = PDBFile(data["mixture_path"])
        topology : Topology = Topology.from_openmm(mix_pdb.topology, uniques)
        positions_np = topology.get_positions().magnitude
        forcefield = ForceField(force_field)
        interchange = Interchange.from_smirnoff(forcefield, topology)
        interchange.box = np.eye(3) * (box_len / 10) * nm
        return positions_np, interchange
