import numpy as np
from src_code.utils.units import k_B
from scipy.integrate import cumulative_trapezoid as cumtpz


def autocorr_fft(temp_comp):
    """Calculates the autocorrelation function of a time series using the Wiener-Khinchin theorem.
    Parameters:
    - temp_comp: The stress tensror component time series (e.g., Pxx, Pyy, Pzz, Pxy, Pxz, Pyz)
    Returns:
    - acf_norm: Normalized autocorrelation function
    """
    N = len(temp_comp)
    temp_comp_cent = temp_comp - np.mean(temp_comp)
    n_fft = 2 ** int(np.ceil(np.log2(2 * N - 1)))
    fft_val = np.fft.fft(temp_comp_cent, n=n_fft)
    psd = fft_val * np.conj(fft_val) 
    acf = np.fft.ifft(psd).real
    acf_norm = acf[:N] / N
    return acf_norm


def calc_viscosity(source_path, start_frame, end_frame, dt, temperature, volume, stress_components=None):
    """
    Calculates Shear Viscosity via Green-Kubo integration.
    Parameters:
    - source_path: Path to the trajectory file (e.g., .npz)
    - start_frame: Starting frame index for analysis
    - end_frame: Ending frame index for analysis
    - dt: Time interval between frames in picoseconds
    - temperature: Temperature of the system in Kelvin
    - volume: Volume of the simulation box in cubic meters
    - stress_components: List of tuples specifying the stress tensor components to analyze (e.g., plain list of strings such as ['Pxx', 'Pyy', 'Pzz', 'Pxy', 'Pxz', 'Pyz'])
    """
    if stress_components is None:
        stress_components = ["P_xy", "P_yz", "P_xz"]
    stress_data = np.load(source_path)
    acfs = {}
    for comp in stress_components:
        data_slice = stress_data[comp][start_frame:end_frame]
        acfs[comp.lower()] = autocorr_fft(data_slice)
    mean_acf = np.mean(list(acfs.values()), axis=0)
    dt_s = dt * 1e-12
    integral = cumtpz(mean_acf, dx=dt_s, initial=0)
    scaling = volume / (k_B * temperature)
    running_visco = scaling * integral
    return running_visco
