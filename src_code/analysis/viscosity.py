import numpy as np
from src_code.utils.units import k_B
from scipy.integrate import cumulative_trapezoid as cumtpz
from src_code.analysis.fft_autocorr import autocorr_fft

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
    Returns:
    - running_visco: The running viscosity as a function of time (in Pascal-seconds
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
