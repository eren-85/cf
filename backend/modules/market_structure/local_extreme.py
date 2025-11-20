import numpy as np
import pandas as pd

def local_extremes(prices, window=5):
    """
    Detect local extremes (peaks and troughs) in price data

    Args:
        prices: numpy array or pandas Series of prices
        window: lookback/lookahead window for extreme detection

    Returns:
        dict with 'peaks' and 'troughs' indices
    """
    if isinstance(prices, pd.Series):
        prices = prices.values

    peaks = []
    troughs = []

    for i in range(window, len(prices) - window):
        # Check if local maximum
        if all(prices[i] >= prices[i-window:i]) and all(prices[i] >= prices[i+1:i+window+1]):
            peaks.append(i)

        # Check if local minimum
        if all(prices[i] <= prices[i-window:i]) and all(prices[i] <= prices[i+1:i+window+1]):
            troughs.append(i)

    return {
        'peaks': peaks,
        'troughs': troughs,
        'peak_values': [prices[i] for i in peaks],
        'trough_values': [prices[i] for i in troughs]
    }

def rolling_extremes(prices, window=5, step=1):
    """
    Detect extremes using a rolling window approach

    Args:
        prices: price data
        window: window size
        step: step size for rolling

    Returns:
        dict of extremes at each step
    """
    extremes_series = []

    for i in range(0, len(prices) - window, step):
        segment = prices[i:i+window]
        extremes_series.append({
            'start': i,
            'end': i + window,
            'max': np.max(segment),
            'min': np.min(segment),
            'max_idx': i + np.argmax(segment),
            'min_idx': i + np.argmin(segment)
        })

    return extremes_series
