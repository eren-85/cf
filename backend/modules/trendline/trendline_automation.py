import numpy as np
from scipy.optimize import minimize

def fit_trendlines_single(data, max_iter=1000):
    """
    Fit a trendline using gradient descent optimization

    Args:
        data: 1D numpy array of prices
        max_iter: maximum iterations for optimization

    Returns:
        numpy array representing the trendline
    """
    if len(data) < 2:
        return None

    x = np.arange(len(data))

    # Define loss function
    def loss_fn(params):
        slope, intercept = params
        line = slope * x + intercept
        # Calculate distance from points to line
        errors = np.abs(data - line)
        return np.sum(errors)

    # Initial guess using linear regression
    slope_init = (data[-1] - data[0]) / len(data)
    intercept_init = data[0]

    # Optimize
    result = minimize(loss_fn, [slope_init, intercept_init], method='BFGS')

    if result.success:
        slope, intercept = result.x
        return slope * x + intercept

    return None

def fit_trendlines_high_low(high, low, max_iter=1000):
    """
    Fit support and resistance trendlines using high and low prices

    Args:
        high: numpy array of high prices
        low: numpy array of low prices
        max_iter: maximum iterations for optimization

    Returns:
        tuple of (support_line, resistance_line)
    """
    if len(high) != len(low) or len(high) < 2:
        return None, None

    x = np.arange(len(high))

    # Fit resistance line to highs
    def resistance_loss(params):
        slope, intercept = params
        line = slope * x + intercept
        # Penalize line going below highs
        errors = np.maximum(high - line, 0) ** 2
        return np.sum(errors)

    # Fit support line to lows
    def support_loss(params):
        slope, intercept = params
        line = slope * x + intercept
        # Penalize line going above lows
        errors = np.maximum(line - low, 0) ** 2
        return np.sum(errors)

    # Optimize resistance
    slope_res = (high[-1] - high[0]) / len(high)
    result_res = minimize(resistance_loss, [slope_res, high[0]], method='BFGS')

    # Optimize support
    slope_sup = (low[-1] - low[0]) / len(low)
    result_sup = minimize(support_loss, [slope_sup, low[0]], method='BFGS')

    resistance = None
    support = None

    if result_res.success:
        slope, intercept = result_res.x
        resistance = slope * x + intercept

    if result_sup.success:
        slope, intercept = result_sup.x
        support = slope * x + intercept

    return support, resistance

def detect_trendline_touches(prices, trendline, threshold=0.02):
    """
    Detect where prices touch the trendline

    Args:
        prices: price data
        trendline: fitted trendline
        threshold: percentage threshold for touch detection

    Returns:
        list of indices where touches occur
    """
    touches = []
    for i, (price, line_val) in enumerate(zip(prices, trendline)):
        if abs(price - line_val) / line_val < threshold:
            touches.append(i)
    return touches
