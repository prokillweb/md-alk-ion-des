from rdkit import Chem
from rdkit.Chem import AllChem
import re


class Molec:
    """
    Creates the 3D compound using SMILES string
    """
    def __init__(self, smiles: str, name: str):
        """Initialise molecule"""
        self.name = name
        self.smiles = smiles
        self.molec = Chem.MolFromSmiles(smiles)
        self.molec = Chem.AddHs(self.molec)
        self._create_stable_3D()

    def _create_stable_3D(self, num_conformers=50, max_iterations=1000):
        """Turn the molecule into 3D of lowest energy conformer"""
        conf_ids = AllChem.EmbedMultipleConfs(
            self.molec, numConfs=num_conformers, randomSeed=42
        )
        if len(conf_ids) == 0:
            raise RuntimeError(
                f'Failed to generate conformers for {self.name}'
            )
        props = AllChem.MMFFGetMoleculeProperties(self.molec)
        if props is None:
            raise RuntimeError(f'Failed to obtain properties for {self.name}')
        conf_energies = []
        for conf_id in conf_ids:
            forcefield = AllChem.MMFFGetMoleculeForceField(
                self.molec, props, confId=conf_id
            )
            forcefield.Minimize(maxIts=max_iterations)
            conf_energy = forcefield.CalcEnergy()
            conf_energies.append((conf_id, conf_energy))
        conf_energies.sort(key=lambda x: x[1])
        for conf in conf_energies[1:]:
            conf_energies.remove(conf)
        
    def construct_pdb(self, path: str):
        """Construct PDB file for specified molecule"""
        valid_pattern = r'[a-zA-Z]+\.pdb'
        if (
                (re.fullmatch(valid_pattern, path))):
            Chem.MolToPDBFile(
                self.molec, f'md-li-ion-des/data/separate/{path}')
        else:
            raise RuntimeError(f'No 3D coordinates for {self.name}')

    def retrieve_xyz(self):
        """Retrieve the xyz coordinates of the molecule"""
        conformer = self.molec.GetConformer()
        xyz_array = conformer.GetPositions()
        return xyz_array
