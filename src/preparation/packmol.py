import re
import subprocess
from pathlib import Path
from src.utils.validator import check_schema
from rdkit import Chem
from rdkit.Chem import Descriptors as dscr
from src.utils.units import N_A
import json
import shutil


class PackMix:
    def __init__(
        self, config_name: str, prep_count: int,
        tolerance=2.0, output_dir='data/mix'
    ):
        """Initialise primary parameters of the packmol file"""
        with open(config_name, "r") as f:
            data = json.load(f)
        self.tolerance = tolerance
        self.mols = data["molecules"]
        self.seed = 145 + (2 * prep_count)
        self.path = Path(output_dir)
        self.path.mkdir(parents=True, exist_ok=True)
        valid_name = r'^[a-zA-Z](?:[a-zA-Z0-9]|[_-](?=[a-zA-Z0-9]))*$'
        self.name = data["system_name"]
        if not re.fullmatch(valid_name, self.name):
            raise RuntimeError("Invalid name, use only letters and digits")
        self.final_path = self.path / self.name

    def validate_system(self) -> None:
        if not check_schema(self.mols):
            raise RuntimeError(
                "Invalid system composition format or missing path"
            )

    def write_input(self) -> float:
        """Write the input file for packmol"""
        input_file_path = f'{self.final_path}.inp'
        #  Initially guessed density: 500 kg m^3 + 35% buffer for packing
        molws = [
            (
                dscr.MolWt(Chem.MolFromSmiles(mol["smiles"]))
                * mol["number"]
            ) / (N_A * 1000)
            for mol in self.mols
        ]
        box_len = ((sum(molws) / 500) ** (1/3) * 1e10) * 1.35
        with open(input_file_path, "w") as input_file:
            intro = [
                f'tolerance {self.tolerance}\n', '\n', 'filetype pdb\n', '\n',
                f'output {self.final_path}.pdb\n', '\n',
                f'seed {self.seed}\n', '\n'
            ]
            input_file.writelines(intro)
            for mol in self.mols:
                body = [
                    f'structure {mol["pdb_path"]}\n', f'  number {mol["number"]}\n',
                    f'  inside box 0. 0. 0. {box_len} {box_len} {box_len}\n',
                    'end structure\n',
                ]
                input_file.writelines(body)
                input_file.write('\n')
        return box_len

    def run_packmol(self) -> None:
        """Run packmol and save the output mixture pdb file"""
        inp_file = f'{self.final_path}.inp'
        packmol_binary = shutil.which('packmol')
        if not packmol_binary:
            print("Critical Error: 'packmol' executable not found")
            return
        command = [packmol_binary]
        try:
            with open(inp_file, 'r') as f:
                result = subprocess.run(
                    command, stdin=f, capture_output=True,
                    text=True, check=True
                )
                if 'SUCCESS!' in result.stdout.upper():
                    print('Successfully created the system')
                else:
                    print('Failed process')
                    print(f"Stdout: {result.stdout}")
                    raise RuntimeError('Packmol failed to create the system')
        except subprocess.CalledProcessError as e:
            print(f'Critical Error (code: {e.returncode})')
            print(f'Stderr: {e.stderr}')
            raise RuntimeError(f'Packmol exited with an error {e.returncode}')
        except FileNotFoundError:
            print(f'Critical Error: File {inp_file} not found')
            raise FileNotFoundError(f'Input file {inp_file} not found for packmol')
