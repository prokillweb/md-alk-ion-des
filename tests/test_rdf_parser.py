import pytest
from src_code.utils.quick_retr import parse_rdf_pair


def test_correct():
    cli_input = ["LIT", "TFS"]
    expected_output = ["LIT", "TFS"]
    assert parse_rdf_pair(cli_input) == expected_output


def test_invalid_len():
    with pytest.raises(ValueError, match="RDF requires --rdf_pair <SEL1> <SEL2>"):
        parse_rdf_pair(["LIT"])
    with pytest.raises(ValueError, match="RDF requires --rdf_pair <SEL1> <SEL2>"):
        parse_rdf_pair(["LIT", "TFS", "DMA"])


def test_empty():
    with pytest.raises(ValueError, match="RDF requires --rdf_pair <SEL1> <SEL2>"):
        parse_rdf_pair([])


def test_with_atoms():
    cli_input = ["LIT", "TFS:O1:O2"]
    expected_output = ["LIT", ("TFS", "O1", "O2")]
    assert parse_rdf_pair(cli_input) == expected_output


def test_with_both_atoms():
    cli_input = ["LIT:Li1", "TFS:O1:O2:O3:O4"]
    expected_output = [("LIT", "Li1"), ("TFS", "O1", "O2", "O3", "O4")]
    assert parse_rdf_pair(cli_input) == expected_output
