"""The script for checking adequacy of composition format
and input for simulation and packing"""
# Components format [{'name': '', 'smiles': '', 'path': '', 'number': X}...and so on]
from pathlib import Path
from rdkit import Chem


def check_schema(compos: list):
    # filter1: all 4-5 keys exist in all dicts ?
    required_keys = ('name', 'smiles', 'path', 'number')
    keys_present = all(all(key in d for key in required_keys) for d in compos)
    # filter2: number of molecules int > 0 ?
    ratios = (comp['number'] for comp in compos)
    ratio_adeq = all(isinstance(num, int) and num > 0 for num in ratios)
    # filter3: path exists ?
    corr_path = all(Path(comp['path']).exists() for comp in compos)
    # filter4: SMILES valid ?
    all_sm_valid = all(Chem.MolFromSmiles(comp['smiles']) for comp in compos)
    return (keys_present and ratio_adeq and corr_path and all_sm_valid)
