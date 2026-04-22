import numpy as np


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
    acf = np.fft.ifft(psd)
    lags = np.arange(N)
    acf_norm = acf[:N] / (N - lags)
    return acf_norm


def calc_viscosity(topology_path, source_path, start_frame, end_frame, dt, output_dir, temperature, volume, stress_components):
    """
    Calculates Shear Viscosity via Green-Kubo integration.
    Parameters:
    - topology_path: Path to the topology file (e.g., .psf, .prmtop, .pdb)
    - source_path: Path to the trajectory file (e.g., .dcd)
    - start_frame: Starting frame index for analysis
    - end_frame: Ending frame index for analysis
    - dt: Time interval between frames in picoseconds
    - output_dir: Directory to save the output results
    - temperature: Temperature of the system in Kelvin
    - volume: Volume of the simulation box in cubic meters
    - stress_components: List of tuples specifying the stress tensor components to analyze (e.g., plain list of strings like ['Pxx', 'Pyy', 'Pzz', 'Pxy', 'Pxz', 'Pyz'])
    """
    pass
