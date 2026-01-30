"""
The script for autogeneration of input files for packmol,
executing packmol and processing output
format of system:
mixture_name = [
{'name': 'component1', 'num': int, 'path': 'path/to/indiv.pdb'},
...
]
"""
import re
import subprocess


class SystemBuilder:
    def __init__(self, name: str, tolerance: float, output_dir='data/mix'):
        """Define initial parameters of file"""
        """
        What exactly?
        -custom tolerance, name, output_directory
        (need to check that with pathlib later on)
        """
        self.tolerance = tolerance
        self.output_dir = output_dir
        valid_name = r'[a-zA-Z]+[0-9]*'
        self.name = None
        if re.fullmatch(valid_name, name):
            self.name = name
        else:
            raise RuntimeError("Invalid name, try again.")

    def define_system(self, compos: list):
        """Accept mixture composition as list of dictionaries"""
        """
        What to implement?
        -Check whether paths are all valid (need pathlib later on) (NOT DONE YET)
        """
        desired_keys = ['path', 'num']
        numbers = [comp['num'] for comp in compos]
        is_dict_adeq = (all(
            all(key in dic for key in desired_keys)
            for dic in compos
        ) and all(isinstance(num, int) for num in numbers)
            and all(num > 0 for num in numbers))
        if is_dict_adeq:
            self.system_components = [
                (comp['path'], comp['num']) for comp in compos
            ]
        else:
            raise RuntimeError("Invalid system composition format!")

    def write_input(self):
        """Write the input file for packmol.inp"""
        """
        What to realise?
        -Need then either manually input box_size or automatically calculate (NOT DONE YET)
        """
        input_file = open(f'data/mix/{self.name}.inp', 'w')
        intro = [
            f'tolerance {self.tolerance}\n', '\n', 'filetype pdb\n', '\n',
            f'output data/mix/{self.name}.pdb\n', '\n'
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
        inp_file = f'data/mix/{self.name}.inp'
        command = ['packmol']
        try:
            with open(inp_file, 'r') as f:
                result = subprocess.run(
                    command, stdin=f, capture_output=True,
                    text=True, check=True
                )
                if 'SUCCESS!' in result.stdout.upper():
                    print('Successful run.')
                else:
                    print('Failed run.')
        except subprocess.CalledProcessError as e:
            print(f'Critical Error (code: {e.returncode})')
            print(f'Stderr: {e.stderr}')
        except FileNotFoundError:
            print('File not found.')

