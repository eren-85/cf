import numpy as np
import pandas as pd

try:
    from modules.trendline.trendline_automation import fit_trendlines_high_low
except ImportError:
    # Fallback for direct execution
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    from trendline.trendline_automation import fit_trendlines_high_low

def detect_breakouts(df: pd.DataFrame, lookback=50, breakout_threshold=0.01):
    """
    Detect trendline breakouts

    Args:
        df: DataFrame with OHLC data
        lookback: number of periods to use for trendline fitting
        breakout_threshold: percentage threshold for breakout confirmation

    Returns:
        list of breakout signals
    """
    breakouts = []

    if len(df) < lookback:
        return breakouts

    for i in range(lookback, len(df)):
        # Get historical data for trendline fitting
        hist_data = df.iloc[i-lookback:i]

        high = hist_data['high'].values
        low = hist_data['low'].values

        # Fit trendlines
        support, resistance = fit_trendlines_high_low(high, low)

        if support is None or resistance is None:
            continue

        # Get current price
        current_close = df.iloc[i]['close']
        current_high = df.iloc[i]['high']
        current_low = df.iloc[i]['low']

        # Check for resistance breakout (bullish)
        resistance_level = resistance[-1]
        if current_close > resistance_level * (1 + breakout_threshold):
            breakouts.append({
                'index': i,
                'timestamp': df.index[i] if hasattr(df.index, '__getitem__') else i,
                'type': 'resistance_breakout',
                'direction': 'bullish',
                'price': current_close,
                'trendline_level': resistance_level,
                'breakout_size': (current_close - resistance_level) / resistance_level
            })

        # Check for support breakdown (bearish)
        support_level = support[-1]
        if current_close < support_level * (1 - breakout_threshold):
            breakouts.append({
                'index': i,
                'timestamp': df.index[i] if hasattr(df.index, '__getitem__') else i,
                'type': 'support_breakdown',
                'direction': 'bearish',
                'price': current_close,
                'trendline_level': support_level,
                'breakout_size': (support_level - current_close) / support_level
            })

    return breakouts

def generate_meta_labels(df: pd.DataFrame, breakouts: list, forward_window=10):
    """
    Generate meta-labels for breakout signals (for ML classification)

    Args:
        df: OHLC DataFrame
        breakouts: list of breakout signals
        forward_window: periods to look forward for validation

    Returns:
        list of breakouts with meta-labels
    """
    labeled_breakouts = []

    for breakout in breakouts:
        idx = breakout['index']

        # Can't label if not enough future data
        if idx + forward_window >= len(df):
            continue

        future_prices = df.iloc[idx:idx+forward_window]['close'].values
        entry_price = breakout['price']

        if breakout['direction'] == 'bullish':
            # Check if price went up
            max_future_price = np.max(future_prices)
            profit = (max_future_price - entry_price) / entry_price

            # Label as successful if profit > 2%
            label = 1 if profit > 0.02 else 0
        else:  # bearish
            # Check if price went down
            min_future_price = np.min(future_prices)
            profit = (entry_price - min_future_price) / entry_price

            # Label as successful if profit > 2%
            label = 1 if profit > 0.02 else 0

        labeled_breakout = breakout.copy()
        labeled_breakout['meta_label'] = label
        labeled_breakout['future_profit'] = profit
        labeled_breakouts.append(labeled_breakout)

    return labeled_breakouts

def backtest_breakout_strategy(df: pd.DataFrame, breakouts: list):
    """
    Backtest breakout trading strategy

    Args:
        df: OHLC DataFrame
        breakouts: list of breakout signals

    Returns:
        dict with backtest results
    """
    trades = []
    equity = 1000  # Starting capital
    equity_curve = [equity]
    position = None

    for breakout in breakouts:
        idx = breakout['index']

        if position is None:
            # Enter position
            position = {
                'entry_idx': idx,
                'entry_price': breakout['price'],
                'direction': breakout['direction'],
                'size': equity * 0.95  # Use 95% of equity
            }
        else:
            # Exit existing position and enter new one
            exit_price = df.iloc[idx]['close']

            if position['direction'] == 'bullish':
                pnl = (exit_price - position['entry_price']) / position['entry_price']
            else:
                pnl = (position['entry_price'] - exit_price) / position['entry_price']

            position['exit_idx'] = idx
            position['exit_price'] = exit_price
            position['pnl'] = pnl
            position['pnl_dollar'] = position['size'] * pnl

            equity += position['pnl_dollar']
            equity_curve.append(equity)

            trades.append(position)

            # Enter new position
            position = {
                'entry_idx': idx,
                'entry_price': breakout['price'],
                'direction': breakout['direction'],
                'size': equity * 0.95
            }

    # Close final position if open
    if position is not None:
        exit_price = df.iloc[-1]['close']

        if position['direction'] == 'bullish':
            pnl = (exit_price - position['entry_price']) / position['entry_price']
        else:
            pnl = (position['entry_price'] - exit_price) / position['entry_price']

        position['exit_idx'] = len(df) - 1
        position['exit_price'] = exit_price
        position['pnl'] = pnl
        position['pnl_dollar'] = position['size'] * pnl

        equity += position['pnl_dollar']
        equity_curve.append(equity)
        trades.append(position)

    # Calculate metrics
    if trades:
        win_rate = len([t for t in trades if t['pnl'] > 0]) / len(trades)
        avg_win = np.mean([t['pnl'] for t in trades if t['pnl'] > 0]) if any(t['pnl'] > 0 for t in trades) else 0
        avg_loss = np.mean([t['pnl'] for t in trades if t['pnl'] < 0]) if any(t['pnl'] < 0 for t in trades) else 0
        total_return = (equity - 1000) / 1000
    else:
        win_rate = 0
        avg_win = 0
        avg_loss = 0
        total_return = 0

    return {
        'trades': trades,
        'num_trades': len(trades),
        'win_rate': win_rate,
        'avg_win': avg_win,
        'avg_loss': avg_loss,
        'total_return': total_return,
        'final_equity': equity,
        'equity_curve': equity_curve
    }
