import numpy as np
import pandas as pd
from typing import List, Dict

def detect_patterns(df: pd.DataFrame) -> Dict:
    """
    Detect various technical analysis patterns

    Args:
        df: DataFrame with OHLC data (open, high, low, close)

    Returns:
        dict with detected patterns
    """
    patterns = {
        'head_and_shoulders': detect_head_and_shoulders(df),
        'double_top': detect_double_top(df),
        'double_bottom': detect_double_bottom(df),
        'triangles': detect_triangles(df),
        'flags': detect_flags(df),
        'support_resistance': detect_support_resistance(df)
    }

    return patterns

def detect_head_and_shoulders(df: pd.DataFrame, tolerance=0.03) -> List[Dict]:
    """
    Detect head and shoulders pattern

    Args:
        df: OHLC DataFrame
        tolerance: price tolerance for pattern recognition

    Returns:
        list of detected patterns
    """
    patterns = []
    prices = df['high'].values

    # Need at least 5 peaks for H&S pattern
    if len(prices) < 50:
        return patterns

    # Find local peaks
    peaks = []
    for i in range(5, len(prices) - 5):
        if all(prices[i] >= prices[i-5:i]) and all(prices[i] >= prices[i+1:i+6]):
            peaks.append({'index': i, 'price': prices[i]})

    # Look for H&S pattern in peaks (left shoulder, head, right shoulder)
    for i in range(len(peaks) - 2):
        left_shoulder = peaks[i]
        head = peaks[i + 1]
        right_shoulder = peaks[i + 2]

        # Check if head is higher than shoulders
        if head['price'] > left_shoulder['price'] and head['price'] > right_shoulder['price']:
            # Check if shoulders are roughly equal
            shoulder_diff = abs(left_shoulder['price'] - right_shoulder['price']) / left_shoulder['price']

            if shoulder_diff < tolerance:
                patterns.append({
                    'type': 'head_and_shoulders',
                    'left_shoulder': left_shoulder,
                    'head': head,
                    'right_shoulder': right_shoulder,
                    'neckline': (left_shoulder['price'] + right_shoulder['price']) / 2
                })

    return patterns

def detect_double_top(df: pd.DataFrame, tolerance=0.02) -> List[Dict]:
    """
    Detect double top pattern

    Args:
        df: OHLC DataFrame
        tolerance: price tolerance

    Returns:
        list of detected patterns
    """
    patterns = []
    prices = df['high'].values

    # Find local peaks
    peaks = []
    for i in range(5, len(prices) - 5):
        if all(prices[i] >= prices[i-5:i]) and all(prices[i] >= prices[i+1:i+6]):
            peaks.append({'index': i, 'price': prices[i]})

    # Look for double tops (two similar peaks)
    for i in range(len(peaks) - 1):
        peak1 = peaks[i]
        peak2 = peaks[i + 1]

        price_diff = abs(peak1['price'] - peak2['price']) / peak1['price']

        if price_diff < tolerance and peak2['index'] - peak1['index'] > 10:
            patterns.append({
                'type': 'double_top',
                'peak1': peak1,
                'peak2': peak2,
                'resistance': (peak1['price'] + peak2['price']) / 2
            })

    return patterns

def detect_double_bottom(df: pd.DataFrame, tolerance=0.02) -> List[Dict]:
    """
    Detect double bottom pattern

    Args:
        df: OHLC DataFrame
        tolerance: price tolerance

    Returns:
        list of detected patterns
    """
    patterns = []
    prices = df['low'].values

    # Find local troughs
    troughs = []
    for i in range(5, len(prices) - 5):
        if all(prices[i] <= prices[i-5:i]) and all(prices[i] <= prices[i+1:i+6]):
            troughs.append({'index': i, 'price': prices[i]})

    # Look for double bottoms
    for i in range(len(troughs) - 1):
        trough1 = troughs[i]
        trough2 = troughs[i + 1]

        price_diff = abs(trough1['price'] - trough2['price']) / trough1['price']

        if price_diff < tolerance and trough2['index'] - trough1['index'] > 10:
            patterns.append({
                'type': 'double_bottom',
                'trough1': trough1,
                'trough2': trough2,
                'support': (trough1['price'] + trough2['price']) / 2
            })

    return patterns

def detect_triangles(df: pd.DataFrame) -> List[Dict]:
    """
    Detect triangle patterns (ascending, descending, symmetric)

    Args:
        df: OHLC DataFrame

    Returns:
        list of detected triangles
    """
    patterns = []

    if len(df) < 20:
        return patterns

    # Get highs and lows for last 20 periods
    recent_highs = df['high'].tail(20).values
    recent_lows = df['low'].tail(20).values

    # Fit trendlines to highs and lows
    x = np.arange(len(recent_highs))

    high_slope = np.polyfit(x, recent_highs, 1)[0]
    low_slope = np.polyfit(x, recent_lows, 1)[0]

    # Classify triangle type
    if abs(high_slope) < 0.001 and low_slope > 0.001:
        patterns.append({
            'type': 'ascending_triangle',
            'resistance': np.mean(recent_highs),
            'support_slope': low_slope
        })
    elif abs(low_slope) < 0.001 and high_slope < -0.001:
        patterns.append({
            'type': 'descending_triangle',
            'support': np.mean(recent_lows),
            'resistance_slope': high_slope
        })
    elif high_slope < -0.001 and low_slope > 0.001:
        patterns.append({
            'type': 'symmetric_triangle',
            'high_slope': high_slope,
            'low_slope': low_slope
        })

    return patterns

def detect_flags(df: pd.DataFrame) -> List[Dict]:
    """
    Detect flag and pennant patterns

    Args:
        df: OHLC DataFrame

    Returns:
        list of detected flags
    """
    patterns = []

    if len(df) < 30:
        return patterns

    prices = df['close'].values

    # Look for strong moves followed by consolidation
    for i in range(20, len(prices) - 10):
        # Check for strong move (pole)
        pole_start = prices[i - 20]
        pole_end = prices[i]
        pole_move = (pole_end - pole_start) / pole_start

        if abs(pole_move) > 0.05:  # At least 5% move
            # Check for consolidation (flag)
            consolidation = prices[i:i+10]
            consolidation_range = (np.max(consolidation) - np.min(consolidation)) / np.mean(consolidation)

            if consolidation_range < 0.03:  # Tight consolidation
                patterns.append({
                    'type': 'bullish_flag' if pole_move > 0 else 'bearish_flag',
                    'pole_start_idx': i - 20,
                    'pole_end_idx': i,
                    'pole_move': pole_move,
                    'consolidation_range': consolidation_range
                })

    return patterns

def detect_support_resistance(df: pd.DataFrame, num_levels=3) -> Dict:
    """
    Detect support and resistance levels

    Args:
        df: OHLC DataFrame
        num_levels: number of S/R levels to detect

    Returns:
        dict with support and resistance levels
    """
    from sklearn.cluster import KMeans

    # Combine highs and lows
    levels = np.concatenate([df['high'].values, df['low'].values])

    # Use KMeans to cluster price levels
    kmeans = KMeans(n_clusters=num_levels * 2, random_state=42, n_init=10)
    kmeans.fit(levels.reshape(-1, 1))

    # Get cluster centers (price levels)
    price_levels = sorted(kmeans.cluster_centers_.flatten())

    current_price = df['close'].iloc[-1]

    support_levels = [level for level in price_levels if level < current_price]
    resistance_levels = [level for level in price_levels if level > current_price]

    return {
        'support': support_levels[-num_levels:] if support_levels else [],
        'resistance': resistance_levels[:num_levels] if resistance_levels else [],
        'current_price': current_price
    }
