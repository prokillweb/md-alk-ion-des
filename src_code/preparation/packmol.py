"""This file contains the PackMix class for preparing the molecular system
using Packmol based on a given configuration file, as well as utility
functions for quick initialization and data retrieval."""
import re
import subprocess
from pathlib import Path
from src_code.utils.validator import check_schema
from rdkit import Chem
from rdkit.Chem import Descriptors as dscr
from src_code.utils.units import N_A
import json


class PackMix:
    """The class for writing, running and saving packmol result"""
    def __init__(self, config_name: str, tolerance=2.0, output_dir='data/mix'):
        """Initialise primary parameters of file"""
        with open(config_name, "r") as f:
            data = json.load(f)
        self.tolerance = tolerance
        self.mols = data["molecules"]
        self.path = Path(output_dir)
        self.path.mkdir(parents=True, exist_ok=True)
        valid_name = r'^[a-zA-Z](?:[a-zA-Z0-9]|[_-](?=[a-zA-Z0-9]))*$'
        self.name = data["system_name"]
        if not re.fullmatch(valid_name, self.name):
            raise RuntimeError("Invalid name, use only letters and digits.")
        self.final_path = self.path / self.name

    def validate_system(self) -> None:
        """Determine whether composition is valid"""
        if not check_schema(self.mols):
            raise RuntimeError(
                "Invalid system composition format or missing path."
            )

    def write_input(self) -> float:
        """Write the input file for packmol"""
        input_file = open(f'{self.final_path}.inp', 'w')
        intro = [
            f'tolerance {self.tolerance}\n', '\n', 'filetype pdb\n', '\n',
            f'output {self.final_path}.pdb\n', '\n'
        ]
        input_file.writelines(intro)
        #  Initially guessed density: 500 kg m^3 + 35% buffer for packing
        molws = [
            (
                dscr.MolWt(Chem.MolFromSmiles(mol["smiles"]))
                * mol["number"]
            ) / (N_A * 1000)
            for mol in self.mols
        ]
        box_len = ((sum(molws) / 500) ** (1/3) * 1e10) * 1.35
        for mol in self.mols:
            body = [
                f'structure {mol["pdb_path"]}\n', f'  number {mol["number"]}\n',
                f'  inside box 0. 0. 0. {box_len} {box_len} {box_len}\n',
                'end structure\n',
            ]
            input_file.writelines(body)
            input_file.write('\n')
        input_file.close()
        return box_len

    def run_packmol(self) -> None:
        """Run packmol and save the output mixture pdb file"""
        inp_file = f'{self.final_path}.inp'
        command = ['packmol']
        try:
            with open(inp_file, 'r') as f:
                result = subprocess.run(
                    command, stdin=f, capture_output=True,
                    text=True, check=True
                )
                if 'SUCCESS!' in result.stdout.upper():
                    print('Successfully created the system.')
                else:
                    print('Failed process.')
        except subprocess.CalledProcessError as e:
            print(f'Critical Error (code: {e.returncode})')
            print(f'Stderr: {e.stdout}')
        except FileNotFoundError:
            print(f'File {inp_file} not found.')
