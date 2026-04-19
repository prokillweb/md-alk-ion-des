import re
from pathlib import Path
from rdkit import Chem


def check_schema(compos: list, mixture_pdb=None, forcefield=None):
    """Validate the composition format, mixture pdb and forcefield
    for simulation and packing"""
    required_keys = {'pdb_path', 'smiles', 'sdf_path', 'number', 'resname', 'mol_name'}
    for index, comp in enumerate(compos):
        # filter1: all 4-5 keys exist in all dicts ?
        missing = required_keys - set(comp.keys())
        if missing:
            raise KeyError(f"Comp {index} missing: {missing}")
        # filter2: number of molecules int > 0 ?
        if not isinstance(comp['number'], int) or comp['number'] <= 0:
            raise ValueError(f"[{comp['mol_name']}] number must be int > 0")
        # filter3: SMILES valid ?
        if (not isinstance(comp['smiles'], str) or
           not Chem.MolFromSmiles(comp['smiles'])):
            raise ValueError(f"[{comp['mol_name']}] invalid SMILES")
        # filter4: path exists ?
        if not Path(comp['pdb_path']).is_file() or not Path(comp['sdf_path']).is_file():
            raise FileNotFoundError(f"[{comp['mol_name']}] path not found")
        # filter5: residue name valid and all residue names unique?
        all_residues = [comp['resname'] for comp in compos]
        residues_unique = len(set(all_residues)) == len(all_residues)
        is_valid_rsd = (isinstance(comp['resname'], str) and
                        bool(re.fullmatch(r'^[A-Z0-9]{3}$',
                                          comp['resname']))
                        and residues_unique)
        if not is_valid_rsd:
            raise ValueError(
                f"[{comp['resname']}] must be uppercase "
                "alphanumeric exactly len 3 and all must be unique"
            )
    # filter6: if mixture's pdb is provided, check it as well, if not, ignore
    if (mixture_pdb and not mixture_pdb.endswith(".pdb") and
            not Path(mixture_pdb).is_file()):
        raise FileNotFoundError("Mixture PDB not found")
    # filter7: if forcefield is provided as well, check it
    if (forcefield and not forcefield.endswith(".offxml") and
            not Path(forcefield).is_file()):
        raise FileNotFoundError("Forcefield not found")
    return True
