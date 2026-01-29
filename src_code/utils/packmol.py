"""
The script for autogeneration of input files for packmol,
executing packmol and processing output

format of system:
mixture_name = [
{'name': 'component1', 'num': int, 'path': 'path/to/indiv.pdb'},
...
]
"""


class SystemBuilder:
    def __init__(self, name: str, tolerance: float, output_dir='data/mix'):
        """Define initial parameters of file"""
        """
        What exactly?
        -custom tolerance, name, output_directory
        (need to check that with pathlib later on)
        """
        self.box_size = None
        self.tolerance = tolerance
        self.name_file = name
        self.output_dir = output_dir

    def define_system(self, compos: list):
        """Accept mixture composition as list of dictionaries"""
        """
        What to implement?
        -Check whether all needed keys exist in dicts (name, path, number) (DONE)
        -Check whether paths are all valid (need pathlib later on) (NOT DONE YET)
        -Check whether number is integer > 0 (DONE)
        -Create a new list containing only values in order in tuples,
        i.e [(path, number), (...), (...)] (DONE)
        -store the list in self.system_components for it to access later (DONE)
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
        -To write a file iterating with loop through the defined components,
        retrieving path and number, bxsz = box size (DONE)
        -Need then either manually input box_size or automatically calculate (NOT DONE YET)
        -
        """
        input_file = open('data/mix/packmol.inp', 'w')
        intro = [
            f'tolerance {str(self.tolerance)}\n', '\n', 'filetype pdb\n', '\n',
            f'output data/mix/{self.name_file}.pdb\n', '\n'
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
        """Execute packmol"""
        pass


ethaline_compos = [
    {'name': 'EG', 'num': 200, 'path': 'data/separate/EG.pdb'},
    {'name': 'chol', 'num': 100, 'path': 'data/separate/CC.pdb'},
    {'name': 'chrd', 'num': 100, 'path': 'data/separate/CL.pdb'}
]
ethaline = SystemBuilder('ethaline', 2.0)
ethaline.define_system(ethaline_compos)
ethaline.write_input()
