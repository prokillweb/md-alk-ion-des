"""
The script for autogeneration of input files for packmol,
executing packmol and processing output
"""
import re
import subprocess
from pathlib import Path


class SystemBuilder:
    def __init__(self, name: str, tolerance: float, output_dir='data/mix'):
        """Define initial parameters of file"""
        self.system_components = None
        self.tolerance = tolerance
        self.path = Path(output_dir)
        self.path.mkdir(parents=True, exist_ok=True)
        valid_name = r'[a-zA-Z]+[0-9]*'
        if not re.fullmatch(valid_name, name):
            raise RuntimeError("Invalid name, use only letters and digits.")
        self.name = name
        self.final_path = self.path / self.name

    def define_system(self, compos: list):
        """Accept mixture composition as list of dictionaries"""
        desired_keys = ['path', 'num']
        numbers = [comp['num'] for comp in compos]
        is_dict_adeq = (all(
            all(key in dic for key in desired_keys)
            for dic in compos
        ) and all(isinstance(num, int) for num in numbers)
            and all(num > 0 for num in numbers)
            and all(Path(comp['path']).exists() for comp in compos))
        if is_dict_adeq:
            self.system_components = [
                (comp['path'], comp['num']) for comp in compos
            ]
        else:
            raise RuntimeError(
                "Invalid system composition format or missing path."
            )

    def write_input(self):
        """Write the input file for packmol.inp"""
        """
        What to realise?
        -Need then either manually input box_size or automatically calculate (NOT DONE YET)
        """
        input_file = open(f'{self.final_path}.inp', 'w')
        intro = [
            f'tolerance {self.tolerance}\n', '\n', 'filetype pdb\n', '\n',
            f'output {self.final_path}.pdb\n', '\n'
        ]
        input_file.writelines(intro)
        for comp in self.system_components:
            body = [
                f'structure {comp[0]}\n', f'  number {comp[1]}\n',
                '  inside box 0. 0. 0. 40. 40. 40.\n', 'end structure\n',
            ]
            input_file.writelines(body)
            input_file.write('\n')
        input_file.close()
   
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
            print(f'Stderr: {e.stderr}')
        except FileNotFoundError:
            print(f'File {inp_file} not found.')


