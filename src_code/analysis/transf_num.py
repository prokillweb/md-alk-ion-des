

def transf_number_ne(
    ion_diffusions: dict, ion_counts: dict, ion_charges: dict
) -> dict:
    """
    Calculates the Transference Number via Nernst-Einstein method
    Parameters:
    - ion_diffusions(dict): Dictionary of diffusion coefficients
    for each ion type (in m^2/s)
    - ion_counts(dict): Dictionary of number of ions for each ion type
    - ion_charges(dict): Dictionary of charges for each ion type
    Returns:
    - t_numbers(dict): Dictionary of transference numbers for each ion type
    """
    contributions = {}
    total_sum = 0.0
    for itype in ion_diffusions:
        val = (ion_counts[itype] * (ion_charges[itype] ** 2) *
               ion_diffusions[itype])
        contributions[itype] = val
        total_sum += val
    t_numbers = {itype: (val / total_sum)
                 for itype, val in contributions.items()}
    return t_numbers


def transf_number_gk():
    pass
