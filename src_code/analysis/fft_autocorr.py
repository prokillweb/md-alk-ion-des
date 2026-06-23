import numpy as np


def autocorr_fft(
    arr_comp: np.ndarray, dt: float, data_freq: int
) -> tuple:
    """
    Calculate the autocorrelation function (ACF) of a time series
    using the Wiener-Khinchin theorem
    Parameters:
    - arr_comp: The array component of the time series
    - dt: The timestep in ps
    - data_freq: The frequency of recording data
    Returns:
    - acf_norm(np.ndarray): Normalised autocorrelation function
    - times(np.ndarray): The corresponding time points for the ACF values
    """
    N = len(arr_comp)
    times = np.arange(0, dt * N * data_freq, dt * data_freq)
    arr_comp_cent = arr_comp - np.mean(arr_comp)
    n_fft = 2 ** int(np.ceil(np.log2(2 * N - 1)))
    fft_val = np.fft.fft(arr_comp_cent, n=n_fft)
    psd = fft_val * np.conj(fft_val)
    acf = np.fft.ifft(psd).real
    lags = np.arange(N)
    N_proper = N - lags
    acf_norm = acf[:N] / N_proper
    return acf_norm, times
