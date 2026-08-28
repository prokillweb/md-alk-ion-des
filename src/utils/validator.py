import re
from pathlib import Path
from rdkit import Chem


def check_schema(
    compos: list, mixture_pdb=None, forcefield=None, check_pdb_sdf=True,
) -> bool:
    """
    Validate the schema of the composition list and optional files.
    Parameters:
    - compos: List of dictionaries representing the composition of the system.
    - mixture_pdb: Optional path to a PDB file representing the mixture.
    - forcefield: Optional path to a forcefield file.
    - check_pdb_sdf: Flag to check the existence of PDB and SDF files.
    Returns:
    - bool: True if the schema is valid, False otherwise.
    """
    # filter1: check if empty
    if not compos:
        raise ValueError("The composition can not be empty")
    required_keys = {'pdb_path', 'smiles', 'sdf_path', 'number',
                     'resname', 'mol_name', "charge"}
    for index, comp in enumerate(compos):
        # filter2: all 4-5 keys exist in all dicts ?
        missing = required_keys - set(comp.keys())
        if missing:
            raise KeyError(
                f"The component at index {index} is missing keys: {missing}"
            )
        # filter3: number of molecules int > 0 ?
        if not isinstance(comp['number'], int) or comp['number'] <= 0:
            raise ValueError(
                f"[{comp['mol_name']}]: 'number' must be a positive integer"
            )
        # filter4: SMILES is string ?
        if not isinstance(comp["smiles"], str):
            raise ValueError(f"[{comp['mol_name']}] SMILES is not a string")
        # filter5: SMILES chemically valid?
        mol = Chem.MolFromSmiles(comp['smiles'])
        if mol is None:
            raise ValueError(
                f"[{comp['mol_name']}]: Invalid or malformed SMILES string"
            )
        # filter6: path exists ?
        if check_pdb_sdf:
            for path_key in ['pdb_path', 'sdf_path']:
                if not Path(comp[path_key]).is_file():
                    raise FileNotFoundError(
                        f"[{comp['mol_name']}]: File not found at {comp[path_key]}"
                    )
        # filter7: residue name uppercase and length 3?
        if not (isinstance(comp['resname'], str) and
                bool(re.fullmatch(r'^[A-Z0-9]{3}$', comp['resname']))):
            raise ValueError(f"[{comp['mol_name']}] invalid residue name")
        # filter8: charge is an integer?
        if not isinstance(comp["charge"], int):
            raise ValueError(
                f"[{comp['mol_name']}] must have an integer charge"
            )
        # filter9: charge consistent with SMILES?
        charge_smiles = Chem.GetFormalCharge(mol)
        if charge_smiles != comp["charge"]:
            raise ValueError(
                f"[{comp['mol_name']}] charge mismatch: "
                f"SMILES={charge_smiles}, provided={comp['charge']}"
            )
    # filter10: whole system is neutral?
    total_charge = sum(comp['charge'] * comp['number'] for comp in compos)
    if total_charge != 0:
        raise ValueError(f"System is not neutral: total charge={total_charge}")
    # filter11: all residue names unique?
    all_residues = [comp['resname'] for comp in compos]
    if not len(set(all_residues)) == len(all_residues):
        raise ValueError(
            "Non-unique residue name"
        )
    # filter12: if mixture pdb is provided, check it as well, if not, ignore
    if mixture_pdb:
        if not mixture_pdb.endswith(".pdb") or not Path(mixture_pdb).is_file():
            raise FileNotFoundError("Mixture PDB not found or invalid")
    # filter13: if forcefield is provided as well, check it
    if forcefield:
        if not forcefield.endswith(".offxml"):
            raise FileNotFoundError("Forcefield file not found or invalid")
    return True
