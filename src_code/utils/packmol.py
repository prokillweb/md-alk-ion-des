"""
The script for autogeneration of input files for packmol,
executing packmol and processing output

format of system:
mixture_name = [
{'name': 'component1', 'number': int, 'path': 'path/to/indiv.pdb'},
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
        -Check whether all needed keys exist in dicts (name, path, number)
        -Check whether paths are all valid (need pathlib later on)
        -Check whether number is integer > 0
        -Create a new list containing only values in order in tuples,
        i.e [(path, number), (...), (...)]
        -store the list in self.system_components for it to access later
        """
        desired_keys = ['path', 'number']
        numbers = [comp['numbers'] for comp in compos]
        """
        check whether all dict in list have required keys and
        whether all values of numbers are integers > 0
        """
        is_dict_adeq = (all(
            all(key in dic for key in desired_keys)
            for dic in compos
        ) and all(isinstance(num, int) for num in numbers)
            and all(num > 0 for num in numbers))
        if is_dict_adeq:
            self.system_components = [
                (comp['path'], comp['number']) for comp in compos
            ]
        else:
            raise RuntimeError("Invalid system composition format!")

    def write_input(self):
        """Write the input file for packmol.inp"""
        """
        What to realise?
        -To write a file iterating with loop through the defined components,
        retrieving path and number, bxsz = box size
        Skeleton:
        structure component_i.pdb
          number {number retrieved from component_i dict}
          inside box 0. 0. 0. {bxsz} {bxsz} {bxsz}
        end structure
        """

    def run_packmol(self):
        """Execute packmol"""
        pass
