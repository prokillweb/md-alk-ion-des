from src_code.utils.units import q_e, k_B

def calc_ne_conductivity(ion_diffusions: dict, ion_counts: dict, ion_charges: dict, temperature: float, volume: float):
    """
    Calculates the Ionic Conductivity via Nernst-Einstein method
    Parameters:
    - ion_diffusions: Dictionary of diffusion coefficients for each ion type (in m^2/s)
    - ion_counts: Dictionary of number of ions for each ion type
    - ion_charges: Dictionary of charges for each ion type
    - temperature: Temperature in Kelvin
    - volume: Volume in m^3
    Returns:
    - ne_conductivity: Ionic conductivity in S/m
    """
    ne_sum = 0.0
    for ion_type in ion_diffusions:
        D_m2_s_i = ion_diffusions[ion_type]
        N_i = ion_counts[ion_type]
        z_i = ion_charges[ion_type]
        ne_sum += (D_m2_s_i * N_i * (z_i ** 2))
    ne_conductivity = ((q_e ** 2) / (k_B * volume * temperature)) * ne_sum
    return ne_conductivity

def calc_gk_conductivity():
    pass