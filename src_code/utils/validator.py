from pathlib import Path
from rdkit import Chem
# Components format [{'name': '', 'smiles': '', 'path': '', 'number': X}]


def check_schema(compos: list, mixture_pdb=None):
    """Validate the composition format for simulation and packing"""
    required_keys = {'name', 'smiles', 'path', 'number'}
    for index, comp in enumerate(compos):
        # filter1: all 4-5 keys exist in all dicts ?
        missing = required_keys - set(comp.keys())
        if missing:
            raise KeyError(f"Comp {index} missing: {missing}")
        # filter2: number of molecules int > 0 ?
        if not isinstance(comp['number'], int) or comp['number'] <= 0:
            raise ValueError(f"[{comp['name']}] number must be int > 0")
        # filter3: SMILES valid ?
        if not Chem.MolFromSmiles(comp['smiles']):
            raise ValueError(f"[{comp['name']}] invalid SMILES")
        # filter4: path exists ?
        if not Path(comp['path']).exists():
            raise FileNotFoundError(f"[{comp['name']}] path not found")
    # filter5: if mixture's pdb is provided, check it as well, if not, ignore
    if mixture_pdb and not Path(mixture_pdb).exists():
        raise FileNotFoundError("Mixture PDB not found")
    return True
