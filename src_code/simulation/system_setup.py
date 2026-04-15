"""The script for initialisation of OpenFF/OpenMM system"""
from openff.toolkit import ForceField, Topology, Molecule
from openff.interchange import Interchange
# from src_code.preparation.molecule_init import MolPreparer
from src_code.utils.validator import check_schema
from src_code.utils.units import nm
from openmm.app import PDBFile
import numpy as np
import json


def initialise_system(config_path: str, box_len: float, force_field: str):
    """Construct OpenMM system based on composition, forcefield and box_len(A)"""
    with open(config_path, "r") as f:
        data = json.load(f)
    if check_schema(data["molecules"], data["mixture_path"], force_field):
        uniques = []
        for mol_data in data["molecules"]:
            sdf_mol = Molecule.from_file(mol_data["sdf_path"])
            sdf_mol.name = mol_data["resname"]
            uniques.append(sdf_mol)
        topology = Topology.from_pdb(
            data["mixture_path"],
            unique_molecules=uniques
        )
        mix_pdb = PDBFile(data["mixture_path"])
        positions_np = mix_pdb.getPositions(asNumpy=True)
        forcefield = ForceField(force_field)
        interchange = Interchange.from_smirnoff(forcefield, topology)
        interchange.box = np.eye(3) * (box_len / 10) * nm
        return positions_np, interchange
