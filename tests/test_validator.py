from src_code.utils.validator import check_schema
import pytest
from pathlib import Path


@pytest.fixture
def correct_config(tmp_path):
    """Valid config with real files must pass"""
    pdb1: Path = tmp_path / "test.pdb"
    sdf1: Path = tmp_path / "test.sdf"
    pdb1.touch()
    sdf1.touch()
    return {
        "mol_name": "test",
        "number": 100,
        "resname": "TST",
        "charge": 0,
        "smiles": "C(=O)(N)N",
        "pdb_path": str(pdb1),
        "sdf_path": str(sdf1),
    }


@pytest.mark.parametrize("faulty_line, expected_err", [
    ({"number": -10}, ValueError),
    ({"charge": -5}, ValueError),
    ({"charge": 1.324}, ValueError),
    ({"smiles": 120}, ValueError),
    ({"smiles": "invalid"}, ValueError),
    ({"resname": 102}, ValueError),
    ({"resname": "wrong"}, ValueError),
    ({"pdb_path": "nonexistent/test.pdb"}, FileNotFoundError),
    ({"sdf_path": "nonexistent/test.sdf"}, FileNotFoundError),
    ("missing_number", KeyError),
])
# filters 2, 3, 4, 5, 6, 7, 8, 9
def test_invalid_cases(correct_config, faulty_line, expected_err):
    if faulty_line == "missing_number":
        bad_config = [correct_config.copy()]
        del bad_config[0]["number"]
    else:
        bad_config = [{**correct_config, **faulty_line}]
    with pytest.raises(expected_err):
        check_schema(bad_config)

# filter 1


def test_empty_list():
    with pytest.raises(ValueError, match="can not be empty"):
        check_schema([])

# filter 10


def test_non_neutral_system(correct_config):
    comp1 = {**correct_config, "smiles": "[Na+]", "resname": "TS1", "charge": 1}
    comp2 = {**correct_config, "smiles": "C", "resname": "TS2", "charge": 0}
    with pytest.raises(ValueError, match="not neutral"):
        check_schema([comp1, comp2])

# filter 11


def test_non_unique_resnames(correct_config, tmp_path):
    pdb2: Path = tmp_path / "test.pdb"
    sdf2: Path = tmp_path / "test.sdf"
    pdb2.touch()
    sdf2.touch()
    comp1 = {**correct_config}
    comp2 = {**correct_config, "mol_path": "mol2", "pdb_path": str(pdb2), "sdf_path": str(sdf2)}
    with pytest.raises(ValueError, match="Non-unique residue name"):
        check_schema([comp1, comp2])

# filters 13, 14


def test_optional_files_fail(correct_config):
    with pytest.raises(FileNotFoundError, match="Mixture PDB"):
        check_schema([correct_config], mixture_pdb="missing.pdb")
    with pytest.raises(FileNotFoundError, match="Forcefield"):
        check_schema([correct_config], forcefield="wrong.txt")


def test_optional_files_pass(correct_config, tmp_path):
    mix: Path = tmp_path / "mix.pdb"
    ff: Path = tmp_path / "ff.offxml"
    mix.touch()
    ff.touch()
    assert check_schema([correct_config], mixture_pdb=str(mix), forcefield=str(ff)) == True
