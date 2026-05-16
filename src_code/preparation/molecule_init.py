"""This file contains the MolPreparer class for preparing the molecule,
including 3D conformer generation and file construction."""
from rdkit import Chem
from rdkit.Chem import AllChem, SDWriter
import re
from openff.toolkit import Molecule


class MolPreparer:
    """The class for preparing the molecule, including 3D conformer
    generation and file construction"""
    def __init__(
        self, smiles: str, mol_name: str, number: int, res_name='UNL'
    ):
        """Initialise the molecule'"""
        valid_name = r'[a-zA-Z]+'
        if (re.fullmatch(valid_name, mol_name)):
            self.mol_name = mol_name
        self.smiles = smiles
        self.molecule = Chem.MolFromSmiles(smiles)
        self.molecule = Chem.AddHs(self.molecule)
        Chem.SanitizeMol(self.molecule)
        self.number = number
        self.residue = res_name
        self.route_pdb = ''
        self.route_sdf = ''
        if self.molecule.GetNumAtoms() > 1:
            self._find_stable_3D()
        else:
            AllChem.EmbedMolecule(self.molecule)
        self.openff_mol = self._convert_to_openff_mol()

    def _find_stable_3D(self, num_conformers=50, max_iterations=1000) -> None:
        """Find the lowest energy conformer"""
        conf_ids = AllChem.EmbedMultipleConfs(
            self.molecule, numConfs=num_conformers, randomSeed=42
        )
        if len(conf_ids) == 0:
            raise RuntimeError(
                f'Failed to generate conformers for {self.mol_name}'
            )
        props = AllChem.MMFFGetMoleculeProperties(self.molecule)
        if props is None:
            raise RuntimeError(
                f'Failed to obtain properties for {self.mol_name}'
            )
        conf_energies = []
        for conf_id in conf_ids:
            forcefield = AllChem.MMFFGetMoleculeForceField(
                self.molecule, props, confId=conf_id
            )
            forcefield.Minimize(maxIts=max_iterations)
            conf_energy = forcefield.CalcEnergy()
            conf_energies.append((conf_id, conf_energy))
        conf_energies.sort(key=lambda x: x[1])
        for conf_id, _ in conf_energies[1:]:
            self.molecule.RemoveConformer(conf_id)

    def _convert_to_openff_mol(self):
        """Convert the rdkit molecule to the OpenFF molecule"""
        openff_mol = Molecule.from_rdkit(self.molecule)
        return openff_mol

    def construct_pdb(self) -> str:
        """Construct PDB file for the specified molecule"""
        Chem.MolToPDBFile(
            self.molecule,
            f'data/separate/{self.mol_name}.pdb', flavor=8
        )
        return self._fix_residue_pdb()

    def _fix_residue_pdb(self) -> str:
        """Replace UNL in PDB file with appropriate
        ligand and trim the charges"""
        self.route_pdb = f'data/separate/{self.mol_name}.pdb'
        with open(self.route_pdb, 'r') as f:
            lines = f.readlines()
        clean_lines = []
        for line in lines:
            if line.startswith(("ATOM", "HETATM")):
                processed_line = line.replace('UNL', self.residue.upper())
                trimmed_line = processed_line[:78].rstrip()
                clean_lines.append(f"{trimmed_line:<78}\n")
            else:
                clean_lines.append(line)
        with open(self.route_pdb, 'w') as f:
            f.writelines(clean_lines)
        return self.route_pdb

    def construct_sdf(self) -> str:
        """Construct SDF file for the specified molecule"""
        self.route_sdf = f'data/separate/{self.mol_name}.sdf'
        with SDWriter(self.route_sdf) as writer:
            writer.write(self.molecule)
        return self.route_sdf
