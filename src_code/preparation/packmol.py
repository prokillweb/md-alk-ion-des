"""The script for writing, running and saving packmol result"""
import re
import subprocess
from pathlib import Path
from src_code.utils.validator import check_schema
from rdkit import Chem
from rdkit.Chem import Descriptors as dscr
from src_code.utils.units import N_A


class SystemBuilder:
    def __init__(self, syst_name: str, tolerance=2.0, output_dir='data/mix'):
        """Define initial parameters of file, name format: {name}"""
        self.system_components = None
        self.tolerance = tolerance
        self.path = Path(output_dir)
        self.path.mkdir(parents=True, exist_ok=True)
        valid_name = r'^[a-zA-Z](?:[a-zA-Z0-9]|[_-](?=[a-zA-Z0-9]))*$'
        if not re.fullmatch(valid_name, syst_name):
            raise RuntimeError("Invalid name, use only letters and digits.")
        self.name = syst_name
        self.final_path = self.path / self.name

    def define_system(self, compos: list):
        """Accept mixture composition as list of dictionaries"""
        if check_schema(compos):
            self.system_components = [
                (comp['path'], comp['number'], comp['smiles'])
                for comp in compos
            ]
        else:
            raise RuntimeError(
                "Invalid system composition format or missing path."
            )

    def write_input(self):
        """Write the input file for packmol.inp"""
        input_file = open(f'{self.final_path}.inp', 'w')
        intro = [
            f'tolerance {self.tolerance}\n', '\n', 'filetype pdb\n', '\n',
            f'output {self.final_path}.pdb\n', '\n'
        ]
        input_file.writelines(intro)
        #  Estimated density: 2000 kg m^3
        molws = [
            (dscr.MolWt(Chem.MolFromSmiles(comp[2]))
             * comp[1]) / (N_A * 1000)
            for comp in self.system_components
        ]
        box_len = (sum(molws) / 2000) ** (1/3) * 1e10 * 2
        for comp in self.system_components:
            body = [
                f'structure {comp[0]}\n', f'  number {comp[1]}\n',
                f'  inside box 0. 0. 0. {box_len} {box_len} {box_len}\n',
                'end structure\n',
            ]
            input_file.writelines(body)
            input_file.write('\n')
        input_file.close()
        return box_len

    def run_packmol(self):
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
