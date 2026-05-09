"""The script for initialisation of OpenFF/OpenMM system"""
from openff.toolkit import ForceField, Molecule, Topology
from openff.interchange import Interchange
from src_code.utils.validator import check_schema
from src_code.utils.units import nm
from openmm.app import PDBFile
import numpy as np
import json


def initialise_system(
    config_path: str, box_len: float, force_field: str
) -> tuple[np.ndarray, Interchange]:
    """
    Initialise the OpenMM system based on the given configuration file,
    box length, and force field.
    Parameters:
    - config_path (str): The path to the JSON configuration file
    containing molecule information and mixture path.
    - box_len (float): The length of the simulation box (in nanometers).
    - force_field (str): The path to the force field file (in OFFXML format).
    Returns:
    - tuple[np.ndarray, Interchange]: A tuple containing the positions
    of the particles as a NumPy array
    and the Interchange object representing the system.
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
        positions_np = np.array(mix_pdb.getPositions())
        topology_ff: Topology = Topology.from_openmm(mix_pdb.topology, uniques)
        forcefield = ForceField(force_field)
        interchange = Interchange.from_smirnoff(forcefield, topology_ff)
        interchange.box = np.eye(3) * (box_len / 10) * nm
        return positions_np, interchange
