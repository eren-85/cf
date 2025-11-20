import numpy as np
from .local_extreme import local_extremes

def hierarchical_extremes(prices, windows=[5, 10, 20, 50]):
    """
    Detect extremes across multiple timeframes (hierarchical structure)

    Args:
        prices: numpy array of prices
        windows: list of window sizes for different timeframes

    Returns:
        dict with extremes for each timeframe
    """
    hierarchy = {}

    for window in windows:
        extremes = local_extremes(prices, window)
        hierarchy[f'tf_{window}'] = extremes

    return hierarchy

def multiscale_structure(prices, windows=[5, 10, 20]):
    """
    Analyze market structure across multiple scales

    Args:
        prices: price data
        windows: list of timeframe windows

    Returns:
        dict with structure analysis for each scale
    """
    structure = {}

    for window in windows:
        extremes = local_extremes(prices, window)

        # Calculate swing size (average distance between peaks and troughs)
        if extremes['peaks'] and extremes['troughs']:
            peak_values = np.array(extremes['peak_values'])
            trough_values = np.array(extremes['trough_values'])

            avg_swing = np.mean(peak_values) - np.mean(trough_values)

            structure[f'scale_{window}'] = {
                'extremes': extremes,
                'avg_swing': avg_swing,
                'num_peaks': len(extremes['peaks']),
                'num_troughs': len(extremes['troughs']),
                'volatility': np.std(prices[-window:]) if window < len(prices) else np.std(prices)
            }

    return structure

def align_extremes(hierarchy):
    """
    Align extremes across different timeframes to find confluence

    Args:
        hierarchy: hierarchical extremes dict

    Returns:
        list of aligned extreme points
    """
    aligned = []

    # Get all timeframes
    timeframes = list(hierarchy.keys())

    if not timeframes:
        return aligned

    # Use the smallest timeframe as reference
    reference_tf = timeframes[0]
    ref_peaks = hierarchy[reference_tf]['peaks']

    # Check each peak in reference timeframe
    for peak_idx in ref_peaks:
        confluence_count = 1  # Count starts at 1 (reference timeframe)

        # Check if this peak aligns with peaks in other timeframes
        for tf in timeframes[1:]:
            tf_peaks = hierarchy[tf]['peaks']

            # Check if any peak in this timeframe is close to our reference peak
            for tf_peak in tf_peaks:
                if abs(tf_peak - peak_idx) <= 5:  # Within 5 bars tolerance
                    confluence_count += 1
                    break

        if confluence_count > 1:
            aligned.append({
                'index': peak_idx,
                'type': 'peak',
                'confluence': confluence_count,
                'timeframes': confluence_count
            })

    return aligned
