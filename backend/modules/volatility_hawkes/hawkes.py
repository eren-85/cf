import numpy as np
import pandas as pd
from scipy import optimize

class HawkesProcess:
    """
    Simple Hawkes process for modeling self-exciting volatility events
    """
    def __init__(self, mu=0.1, alpha=0.5, beta=1.0):
        """
        Args:
            mu: baseline intensity
            alpha: self-excitation parameter
            beta: decay rate
        """
        self.mu = mu
        self.alpha = alpha
        self.beta = beta

    def intensity(self, t, event_times):
        """
        Calculate intensity at time t given past events

        Args:
            t: current time
            event_times: array of past event times

        Returns:
            intensity value
        """
        if len(event_times) == 0:
            return self.mu

        past_events = event_times[event_times < t]

        if len(past_events) == 0:
            return self.mu

        # Sum of exponentially decaying contributions from past events
        excitation = self.alpha * np.sum(np.exp(-self.beta * (t - past_events)))

        return self.mu + excitation

    def fit(self, event_times):
        """
        Fit Hawkes parameters using MLE

        Args:
            event_times: array of event occurrence times
        """
        def neg_log_likelihood(params):
            mu, alpha, beta = params

            if mu <= 0 or alpha <= 0 or beta <= 0 or alpha >= beta:
                return 1e10

            # Calculate log-likelihood
            ll = 0
            for i, t in enumerate(event_times):
                past_events = event_times[:i]
                intensity = mu + alpha * np.sum(np.exp(-beta * (t - past_events)))
                ll += np.log(intensity)

            # Subtract integral term
            T = event_times[-1]
            integral = mu * T + (alpha / beta) * np.sum(1 - np.exp(-beta * (T - event_times)))
            ll -= integral

            return -ll

        # Optimize
        result = optimize.minimize(
            neg_log_likelihood,
            [self.mu, self.alpha, self.beta],
            method='L-BFGS-B',
            bounds=[(0.01, 10), (0.01, 5), (0.01, 10)]
        )

        if result.success:
            self.mu, self.alpha, self.beta = result.x

def detect_volatility_events(df: pd.DataFrame, threshold_percentile=90):
    """
    Detect high volatility events based on candle range

    Args:
        df: OHLC DataFrame
        threshold_percentile: percentile for event detection

    Returns:
        array of event times (indices)
    """
    # Calculate candle ranges
    ranges = (df['high'] - df['low']) / df['close']

    # Detect events above threshold
    threshold = np.percentile(ranges, threshold_percentile)

    event_indices = np.where(ranges > threshold)[0]

    return event_indices

def hawkes_strategy(df: pd.DataFrame, lookback=100, threshold_percentile=90):
    """
    Generate trading signals using Hawkes process on volatility

    Args:
        df: OHLC DataFrame
        lookback: periods for Hawkes fitting
        threshold_percentile: percentile for volatility event detection

    Returns:
        dict with signals and analysis
    """
    signals = []
    hawkes = HawkesProcess()

    for i in range(lookback, len(df)):
        # Get historical data
        hist_df = df.iloc[i-lookback:i]

        # Detect volatility events in history
        event_indices = detect_volatility_events(hist_df, threshold_percentile)

        if len(event_indices) < 3:
            continue

        # Fit Hawkes process
        try:
            hawkes.fit(event_indices.astype(float))
        except:
            continue

        # Calculate current intensity
        current_intensity = hawkes.intensity(lookback, event_indices.astype(float))

        # Calculate average historical intensity
        avg_intensity = hawkes.mu

        # Generate signal based on intensity
        if current_intensity > avg_intensity * 2:
            # High intensity -> expect more volatility -> reduce position or stay out
            signal = 'reduce'
        elif current_intensity < avg_intensity * 0.5:
            # Low intensity -> calm period -> can increase position
            signal = 'increase'
        else:
            signal = 'neutral'

        signals.append({
            'index': i,
            'timestamp': df.index[i] if hasattr(df.index, '__getitem__') else i,
            'signal': signal,
            'intensity': current_intensity,
            'avg_intensity': avg_intensity,
            'mu': hawkes.mu,
            'alpha': hawkes.alpha,
            'beta': hawkes.beta
        })

    return {
        'signals': signals,
        'num_signals': len(signals)
    }

def analyze_volatility_clustering(df: pd.DataFrame, window=50):
    """
    Analyze volatility clustering using Hawkes framework

    Args:
        df: OHLC DataFrame
        window: rolling window size

    Returns:
        dict with clustering analysis
    """
    ranges = (df['high'] - df['low']) / df['close']

    # Detect all volatility events
    threshold = np.percentile(ranges, 75)
    all_events = np.where(ranges > threshold)[0]

    if len(all_events) < 10:
        return {
            'clustering_detected': False,
            'events': all_events.tolist()
        }

    # Fit Hawkes to all events
    hawkes = HawkesProcess()

    try:
        hawkes.fit(all_events.astype(float))
    except:
        return {
            'clustering_detected': False,
            'events': all_events.tolist()
        }

    # Check for clustering (alpha close to beta indicates clustering)
    branching_ratio = hawkes.alpha / hawkes.beta
    clustering_detected = branching_ratio > 0.5

    return {
        'clustering_detected': clustering_detected,
        'branching_ratio': branching_ratio,
        'mu': hawkes.mu,
        'alpha': hawkes.alpha,
        'beta': hawkes.beta,
        'events': all_events.tolist(),
        'num_events': len(all_events)
    }
