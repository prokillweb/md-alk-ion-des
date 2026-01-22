from rdkit import Chem
from rdkit.Chem import AllChem


class Molec:
    """
    Creates the 3D compound using SMILES string
    """
    def __init__(self, smiles, name):
        """Initialise molecule"""
        self.name = name
        self.smiles = smiles
        self.molec = Chem.MolFromSmiles(smiles)
        self.molec = Chem.AddHs(self.molec)
        self._create_3D()

    def _create_3D(self):
        """Turn the molecule into 3D"""
        AllChem.EmbedMolecule(self.molec, randomSeed=42)
        AllChem.MMFFOptimizeMolecule(self.molec, maxIters=200)

    def retrieve_xyz(self):
        """Retrieve the xyz coordinates of the molecule"""
        conformer = self.molec.GetConformer()
        xyz_array = conformer.GetPositions()
        print(type(xyz_array))
        return xyz_array
