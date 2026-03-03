"""The script for initialisation of OpenFF/OpenMM system"""
from openff.toolkit import ForceField, Topology
from openff.interchange import Interchange
from src_code.preparation.molecule_init import Molec
from src_code.utils.validator import check_schema
from src_code.utils.units import nm
from openmm.app import PDBFile
import numpy as np


def initialise_system(pdb_file: str, components: list,
                      box_len: float, force_field='openff-2.2.0.offxml',):
    """Construct OpenMM system based on composition, forcefield and box_len(A)"""
    if check_schema(components, pdb_file, force_field):
        uniques = []
        for comp in components:
            mol = Molec(
                comp['smiles'], comp['name'], 1, comp['resname']
            ).openff_mol
            uniques.append(mol)
        topology = Topology.from_pdb(
            pdb_file,
            unique_molecules=uniques
        )
        mix_pdb = PDBFile(pdb_file)
        positions_np = mix_pdb.getPositions(asNumpy=True)
        forcefield = ForceField(force_field)
        interchange = Interchange.from_smirnoff(forcefield, topology)
        interchange.box = np.eye(3) * (box_len / 10) * nm
        return [positions_np, interchange]
