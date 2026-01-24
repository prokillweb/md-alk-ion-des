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
        self._create_stable_3D()

    def _create_stable_3D(self, num_conformers=50, max_iterations=1000):
        """Turn the molecule into 3D of lowest energy conformer"""
        conf_ids = AllChem.EmbedMultipleConfs(
            self.molec, numConfs=num_conformers, randomSeed=42
        )
        props = AllChem.MMFFGetMoleculeProperties(self.molec)
        conf_energies = []
        for conf_id in conf_ids:
            forcefield = AllChem.MMFFGetMoleculeForceField(
                self.molec, props, confId=conf_id
            )
            forcefield.Minimize(maxIts=max_iterations)
            conf_energy = forcefield.CalcEnergy()
            conf_energies.append((conf_id, conf_energy))
        conf_energies.sort(key=lambda x: x[1])
        lowest_conf_id = conf_energies[0][0]
        lowest_conf = Chem.Mol(self.molec)
        lowest_conf.RemoveAllConformers()
        lowest_conf.AddConformer(self.molec.GetConformer(lowest_conf_id))
        self.molec = lowest_conf
    
    def retrieve_xyz(self):
        """Retrieve the xyz coordinates of the molecule"""
        conformer = self.molec.GetConformer()
        xyz_array = conformer.GetPositions()
        return xyz_array
