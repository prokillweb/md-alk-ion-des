import numpy as np


def autocorr_fft(
    arr_comp: np.ndarray, dt: float, data_freq: int
) -> tuple[np.ndarray, np.ndarray]:
    """
    Calculate the autocorrelation function (ACF) of a time series
    using the Wiener-Khinchin theorem
    Parameters:
    - arr_comp: The array component of the time series
    - dt: The timestep in ps
    - data_freq: The frequency of recording data
    Returns:
    - acf_norm: Normalised & biased autocorrelation function
    - times: The corresponding time points for the ACF values
    """
    N = len(arr_comp)
    times = np.arange(0, dt * N * data_freq, dt * data_freq)
    arr_comp_cent = arr_comp - np.mean(arr_comp)
    n_fft = 2 ** int(np.ceil(np.log2(2 * N - 1)))
    fft_val = np.fft.fft(arr_comp_cent, n=n_fft)
    psd = fft_val * np.conj(fft_val)
    acf = np.fft.ifft(psd).real[:N]
    lags = np.arange(N)
    N_proper = N - lags
    acf_correct = acf / N_proper
    cutoff = int(0.75 * N)
    acf_norm = acf_correct[:cutoff]
    times_norm = times[:cutoff]
    return acf_norm, times_norm
