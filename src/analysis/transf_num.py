from src.utils.vol_csv import append_to_csv
import json


def transf_number_ne(
    config_path: str, ion_diffusions: dict,
    ion_counts: dict, ion_charges: dict
) -> None:
    """
    Calculate the Nernst-Einstein transport number using the
    diffusion coefficients, ion counts, and charges of the ionic species
    Parameters:
    - config_path: The path to JSON configuration file
    - ion_diffusions: Dictionary mapping ion types
    to their diffusion coefficients (m^2/s)
    - ion_counts: Dictionary mapping ion types to their counts in the system
    - ion_charges: Dictionary mapping ion types to their charges (int)
    """
    with open(config_path, "r") as f:
        cfg = json.load(f)
    contributions = {}
    total_sum = 0.0
    for itype in ion_diffusions:
        val = (ion_counts[itype] * (ion_charges[itype] ** 2) *
               ion_diffusions[itype])
        contributions[itype] = val
        total_sum += val
    for itype, val in contributions.items():
        t_num = val / total_sum
        prop_name = f"{itype}_transf_num_ne"
        append_to_csv(cfg["output"]["an_csv"], prop_name, t_num)
