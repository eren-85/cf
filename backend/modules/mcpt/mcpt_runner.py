import numpy as np
import pandas as pd
from typing import Callable, Dict

def permute_bars(df: pd.DataFrame) -> pd.DataFrame:
    """
    Permute bars randomly while maintaining OHLC integrity

    Args:
        df: OHLC DataFrame

    Returns:
        permuted DataFrame
    """
    permuted = df.copy()
    indices = np.random.permutation(len(df))
    permuted = permuted.iloc[indices].reset_index(drop=True)
    return permuted

def donchian_strategy(df: pd.DataFrame, period=20) -> Dict:
    """
    Simple Donchian channel breakout strategy

    Args:
        df: OHLC DataFrame
        period: lookback period for channel

    Returns:
        dict with strategy results
    """
    signals = []
    position = 0
    trades = []

    for i in range(period, len(df)):
        # Calculate Donchian channel
        high_channel = df['high'].iloc[i-period:i].max()
        low_channel = df['low'].iloc[i-period:i].min()

        current_close = df['close'].iloc[i]

        # Generate signals
        if current_close > high_channel and position <= 0:
            # Buy signal
            if position < 0:
                # Close short
                trades.append({
                    'exit_price': current_close,
                    'type': 'close_short'
                })
            signals.append('buy')
            position = 1
            trades.append({
                'entry_price': current_close,
                'type': 'long'
            })

        elif current_close < low_channel and position >= 0:
            # Sell signal
            if position > 0:
                # Close long
                trades.append({
                    'exit_price': current_close,
                    'type': 'close_long'
                })
            signals.append('sell')
            position = -1
            trades.append({
                'entry_price': current_close,
                'type': 'short'
            })
        else:
            signals.append('hold')

    # Calculate returns
    returns = []
    for i in range(0, len(trades) - 1, 2):
        if i + 1 < len(trades):
            entry = trades[i]
            exit_trade = trades[i + 1]

            if entry['type'] == 'long':
                ret = (exit_trade['exit_price'] - entry['entry_price']) / entry['entry_price']
            else:  # short
                ret = (entry['entry_price'] - exit_trade['exit_price']) / entry['entry_price']

            returns.append(ret)

    total_return = np.sum(returns) if returns else 0
    sharpe = np.mean(returns) / np.std(returns) if returns and np.std(returns) > 0 else 0

    return {
        'total_return': total_return,
        'sharpe': sharpe,
        'num_trades': len(returns),
        'returns': returns
    }

def moving_average_strategy(df: pd.DataFrame, short_period=10, long_period=30) -> Dict:
    """
    Moving average crossover strategy

    Args:
        df: OHLC DataFrame
        short_period: short MA period
        long_period: long MA period

    Returns:
        dict with strategy results
    """
    df = df.copy()
    df['ma_short'] = df['close'].rolling(short_period).mean()
    df['ma_long'] = df['close'].rolling(long_period).mean()

    position = 0
    trades = []

    for i in range(long_period, len(df)):
        if df['ma_short'].iloc[i] > df['ma_long'].iloc[i] and position <= 0:
            # Buy signal
            if position < 0:
                trades.append({'exit_price': df['close'].iloc[i], 'type': 'close_short'})
            position = 1
            trades.append({'entry_price': df['close'].iloc[i], 'type': 'long'})

        elif df['ma_short'].iloc[i] < df['ma_long'].iloc[i] and position >= 0:
            # Sell signal
            if position > 0:
                trades.append({'exit_price': df['close'].iloc[i], 'type': 'close_long'})
            position = -1
            trades.append({'entry_price': df['close'].iloc[i], 'type': 'short'})

    # Calculate returns
    returns = []
    for i in range(0, len(trades) - 1, 2):
        if i + 1 < len(trades):
            entry = trades[i]
            exit_trade = trades[i + 1]

            if entry['type'] == 'long':
                ret = (exit_trade['exit_price'] - entry['entry_price']) / entry['entry_price']
            else:
                ret = (entry['entry_price'] - exit_trade['exit_price']) / entry['entry_price']

            returns.append(ret)

    total_return = np.sum(returns) if returns else 0
    sharpe = np.mean(returns) / np.std(returns) if returns and np.std(returns) > 0 else 0

    return {
        'total_return': total_return,
        'sharpe': sharpe,
        'num_trades': len(returns),
        'returns': returns
    }

def run_permutation_test(df: pd.DataFrame, strategy_type='donchian', n_permutations=1000, **strategy_params) -> Dict:
    """
    Run Monte Carlo permutation test on a trading strategy

    Args:
        df: OHLC DataFrame
        strategy_type: 'donchian' or 'moving_average'
        n_permutations: number of permutations to run
        strategy_params: additional parameters for strategy

    Returns:
        dict with test results
    """
    # Select strategy
    if strategy_type == 'donchian':
        strategy_fn = lambda data: donchian_strategy(data, **strategy_params)
    elif strategy_type == 'moving_average':
        strategy_fn = lambda data: moving_average_strategy(data, **strategy_params)
    else:
        raise ValueError(f"Unknown strategy type: {strategy_type}")

    # Run strategy on original data
    original_result = strategy_fn(df)
    original_metric = original_result['total_return']

    # Run permutation tests
    permuted_metrics = []

    for _ in range(n_permutations):
        # Permute data
        permuted_df = permute_bars(df)

        # Run strategy on permuted data
        try:
            permuted_result = strategy_fn(permuted_df)
            permuted_metrics.append(permuted_result['total_return'])
        except:
            # Skip if strategy fails on permuted data
            continue

    # Calculate p-value
    if permuted_metrics:
        p_value = np.sum(np.array(permuted_metrics) >= original_metric) / len(permuted_metrics)
    else:
        p_value = 1.0

    # Calculate statistics
    permuted_mean = np.mean(permuted_metrics) if permuted_metrics else 0
    permuted_std = np.std(permuted_metrics) if permuted_metrics else 0

    # Determine if strategy is significant
    is_significant = p_value < 0.05

    return {
        'original_return': original_metric,
        'original_sharpe': original_result['sharpe'],
        'original_num_trades': original_result['num_trades'],
        'permuted_mean': permuted_mean,
        'permuted_std': permuted_std,
        'p_value': p_value,
        'is_significant': is_significant,
        'n_permutations': len(permuted_metrics),
        'permuted_distribution': permuted_metrics[:100]  # Return first 100 for visualization
    }

def walk_forward_mcpt(df: pd.DataFrame, strategy_type='donchian', n_splits=5, n_permutations=500, **strategy_params) -> Dict:
    """
    Walk-forward analysis with MCPT

    Args:
        df: OHLC DataFrame
        strategy_type: strategy to test
        n_splits: number of walk-forward splits
        n_permutations: permutations per split
        strategy_params: strategy parameters

    Returns:
        dict with walk-forward results
    """
    split_size = len(df) // n_splits
    results = []

    for i in range(n_splits - 1):
        # Define in-sample and out-of-sample periods
        train_start = i * split_size
        train_end = (i + 1) * split_size
        test_start = train_end
        test_end = min(test_start + split_size, len(df))

        train_df = df.iloc[train_start:train_end]
        test_df = df.iloc[test_start:test_end]

        # Run MCPT on training data
        mcpt_result = run_permutation_test(train_df, strategy_type, n_permutations, **strategy_params)

        # Test on out-of-sample data if significant
        if mcpt_result['is_significant']:
            if strategy_type == 'donchian':
                oos_result = donchian_strategy(test_df, **strategy_params)
            else:
                oos_result = moving_average_strategy(test_df, **strategy_params)

            results.append({
                'split': i,
                'in_sample_significant': True,
                'in_sample_p_value': mcpt_result['p_value'],
                'in_sample_return': mcpt_result['original_return'],
                'out_of_sample_return': oos_result['total_return'],
                'out_of_sample_sharpe': oos_result['sharpe']
            })
        else:
            results.append({
                'split': i,
                'in_sample_significant': False,
                'in_sample_p_value': mcpt_result['p_value'],
                'in_sample_return': mcpt_result['original_return'],
                'out_of_sample_return': 0,
                'out_of_sample_sharpe': 0
            })

    # Aggregate results
    avg_oos_return = np.mean([r['out_of_sample_return'] for r in results if r['in_sample_significant']])
    num_significant = sum([1 for r in results if r['in_sample_significant']])

    return {
        'results': results,
        'avg_out_of_sample_return': avg_oos_return,
        'num_significant_periods': num_significant,
        'total_periods': len(results)
    }
