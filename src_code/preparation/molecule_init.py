from rdkit import Chem
from rdkit.Chem import AllChem
import re
from openff.toolkit import Molecule


class Molec:
    """Creates the 3D compound using SMILES string"""
    def __init__(self, smiles: str, name: str, number: int, res_name='UNL'):
        """Initialise molecule, name format: '{name}.pdb'"""
        self.name = name
        self.smiles = smiles
        self.molec = Chem.MolFromSmiles(smiles)
        self.molec = Chem.AddHs(self.molec)
        self.number = number
        self.route = ''
        self.residue = res_name
        self._create_stable_3D()
        self.openff_mol = self._convert_to_openff_mol()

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
        for conf_id, _ in conf_energies[1:]:
            self.molec.RemoveConformer(conf_id)

    def _convert_to_openff_mol(self):
        """Convert the rdkit molecule to the OpenFF molecule"""
        openff_mol = Molecule.from_rdkit(self.molec)
        return openff_mol

    def construct_pdb(self):
        """Construct PDB file for specified molecule"""
        valid_pattern = r'[a-zA-Z]+\.pdb'
        if ((re.fullmatch(valid_pattern, self.name))):
            Chem.MolToPDBFile(
                self.molec, f'data/separate/{self.name}')
            return self._fix_residue_pdb()
        else:
            raise RuntimeError(f'No 3D coordinates for {self.name}')

    def _fix_residue_pdb(self) -> str:
        """Replace UNL in PDB with appropriate ligand ID"""
        with open(f'data/separate/{self.name}', 'r') as f:
            pdb = f.read()
        new_pdb = pdb.replace('UNL', self.residue.upper())
        with open(f'data/separate/{self.name}', 'w') as f:
            f.write(new_pdb)
        self.route = f'data/separate/{self.name}'
        return self.route

    def retrieve_xyz(self):
        """Retrieve the xyz coordinates of the molecule"""
        conformer = self.molec.GetConformer()
        xyz_array = conformer.GetPositions()
        return xyz_array
