"""This script is for generation of system"""
from openff.toolkit import ForceField, Topology
from openff.interchange import Interchange
from src_code.preparation.molecule_init import Molec
from src_code.utils.validator import check_schema
from openmm.app import PDBFile
# Format of components [{'name': '', 'smiles': '', 'path': '', 'number': X, 'resname': ''}...]


def initialise_system(pdb_file: str, components: list, force_field: str):
    """Construct OpenMM system based on composition and forcefield"""
    if check_schema(components, pdb_file, force_field):
        uniques = []
        for comp in components:
            mol = Molec(
                comp['smiles'], comp['name'], comp['resname']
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
        system = interchange.to_openmm_system()
        return [system, topology, positions_np, interchange]
