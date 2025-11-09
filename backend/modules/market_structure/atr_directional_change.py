import numpy as np
import pandas as pd

def calculate_atr(high, low, close, period=14):
    """
    Calculate Average True Range (ATR)

    Args:
        high: high prices
        low: low prices
        close: close prices
        period: ATR period

    Returns:
        ATR values
    """
    if isinstance(high, list):
        high = np.array(high)
        low = np.array(low)
        close = np.array(close)

    # Calculate True Range
    tr1 = high - low
    tr2 = np.abs(high - np.roll(close, 1))
    tr3 = np.abs(low - np.roll(close, 1))

    tr = np.maximum(tr1, np.maximum(tr2, tr3))
    tr[0] = tr1[0]  # First TR is just high - low

    # Calculate ATR using exponential moving average
    atr = pd.Series(tr).ewm(span=period, adjust=False).mean().values

    return atr

def detect_directional_change(close, atr, threshold_multiplier=1.0):
    """
    Detect directional changes using ATR-based threshold

    Args:
        close: close prices
        atr: ATR values
        threshold_multiplier: multiplier for ATR threshold

    Returns:
        dict with directional change points
    """
    if isinstance(close, list):
        close = np.array(close)

    changes = []
    current_direction = None  # 'up' or 'down'
    extreme_price = close[0]
    extreme_idx = 0

    for i in range(1, len(close)):
        threshold = atr[i] * threshold_multiplier

        if current_direction is None:
            # Initialize direction
            if close[i] > close[i-1]:
                current_direction = 'up'
            else:
                current_direction = 'down'
            extreme_price = close[i]
            extreme_idx = i
            continue

        if current_direction == 'up':
            if close[i] > extreme_price:
                extreme_price = close[i]
                extreme_idx = i

            # Check for downward reversal
            if extreme_price - close[i] > threshold:
                changes.append({
                    'index': extreme_idx,
                    'type': 'peak',
                    'price': extreme_price,
                    'reversal_index': i,
                    'reversal_price': close[i]
                })
                current_direction = 'down'
                extreme_price = close[i]
                extreme_idx = i

        else:  # current_direction == 'down'
            if close[i] < extreme_price:
                extreme_price = close[i]
                extreme_idx = i

            # Check for upward reversal
            if close[i] - extreme_price > threshold:
                changes.append({
                    'index': extreme_idx,
                    'type': 'trough',
                    'price': extreme_price,
                    'reversal_index': i,
                    'reversal_price': close[i]
                })
                current_direction = 'up'
                extreme_price = close[i]
                extreme_idx = i

    return {
        'changes': changes,
        'num_changes': len(changes)
    }

def atr_based_structure(df, atr_period=14, threshold_multiplier=1.0):
    """
    Analyze market structure using ATR-based directional changes

    Args:
        df: DataFrame with OHLC data
        atr_period: ATR calculation period
        threshold_multiplier: multiplier for reversal threshold

    Returns:
        dict with structure analysis
    """
    # Calculate ATR
    atr = calculate_atr(df['high'].values, df['low'].values, df['close'].values, atr_period)

    # Detect directional changes
    dc = detect_directional_change(df['close'].values, atr, threshold_multiplier)

    # Calculate swing statistics
    if dc['changes']:
        swing_sizes = []
        for i in range(1, len(dc['changes'])):
            swing = abs(dc['changes'][i]['price'] - dc['changes'][i-1]['price'])
            swing_sizes.append(swing)

        return {
            'changes': dc['changes'],
            'num_changes': dc['num_changes'],
            'avg_swing': np.mean(swing_sizes) if swing_sizes else 0,
            'max_swing': np.max(swing_sizes) if swing_sizes else 0,
            'min_swing': np.min(swing_sizes) if swing_sizes else 0,
            'atr': atr.tolist()
        }

    return {
        'changes': [],
        'num_changes': 0,
        'avg_swing': 0,
        'max_swing': 0,
        'min_swing': 0,
        'atr': atr.tolist()
    }
