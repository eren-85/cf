from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
import os
import sys

# Add modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))

app = Flask(__name__)
CORS(app)

# Sample data endpoint
@app.route('/api/sample-data', methods=['GET'])
def get_sample_data():
    """Get sample BTCUSDT data"""
    try:
        # Get the data file path relative to the backend directory
        base_dir = os.path.dirname(os.path.abspath(__file__))
        data_file = os.path.join(os.path.dirname(base_dir), 'data', 'BTCUSDT3600.csv')
        df = pd.read_csv(data_file)
        return jsonify({
            'success': True,
            'data': df.to_dict('records')
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Upload custom data
@app.route('/api/upload-data', methods=['POST'])
def upload_data():
    """Upload custom price data"""
    try:
        data = request.json
        df = pd.DataFrame(data)
        return jsonify({
            'success': True,
            'message': 'Data uploaded successfully',
            'rows': len(df)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Trendline Detection Module
@app.route('/api/trendline/detect', methods=['POST'])
def detect_trendlines():
    """Detect trendlines using gradient descent"""
    try:
        from trendline.trendline_automation import fit_trendlines_single, fit_trendlines_high_low

        data = request.json
        prices = np.array(data['prices'])
        mode = data.get('mode', 'single')  # 'single' or 'high_low'

        if mode == 'high_low':
            high_prices = np.array(data['high'])
            low_prices = np.array(data['low'])
            support, resistance = fit_trendlines_high_low(high_prices, low_prices)
            result = {
                'support': support.tolist() if support is not None else None,
                'resistance': resistance.tolist() if resistance is not None else None
            }
        else:
            trendline = fit_trendlines_single(prices)
            result = {
                'trendline': trendline.tolist() if trendline is not None else None
            }

        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Market Structure Module
@app.route('/api/market-structure/extremes', methods=['POST'])
def get_market_extremes():
    """Detect local and hierarchical extremes"""
    try:
        from market_structure.local_extreme import local_extremes

        data = request.json
        prices = np.array(data['prices'])
        window = data.get('window', 5)

        # Get local extremes
        extremes = local_extremes(prices, window)

        return jsonify({
            'success': True,
            'data': {
                'extremes': extremes.tolist() if extremes is not None else []
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/market-structure/hierarchical', methods=['POST'])
def get_hierarchical_extremes():
    """Detect hierarchical extremes across timeframes"""
    try:
        from market_structure.hierarchical_extremes import hierarchical_extremes

        data = request.json
        prices = np.array(data['prices'])
        windows = data.get('windows', [5, 10, 20])

        # Get hierarchical extremes
        hierarchy = hierarchical_extremes(prices, windows)

        return jsonify({
            'success': True,
            'data': {'hierarchy': hierarchy}
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Technical Analysis Patterns Module
@app.route('/api/technical-analysis/patterns', methods=['POST'])
def detect_ta_patterns():
    """Detect technical analysis patterns"""
    try:
        from technical_analysis.pattern_detector import detect_patterns

        data = request.json
        df = pd.DataFrame(data['candles'])

        patterns = detect_patterns(df)

        return jsonify({
            'success': True,
            'data': {'patterns': patterns}
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Trendline Breakout Module
@app.route('/api/trendline-breakout/detect', methods=['POST'])
def detect_trendline_breakouts():
    """Detect trendline breakouts"""
    try:
        from trendline_breakout.trendline_breakout import detect_breakouts

        data = request.json
        df = pd.DataFrame(data['candles'])

        breakouts = detect_breakouts(df)

        return jsonify({
            'success': True,
            'data': {'breakouts': breakouts}
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Volatility Hawkes Module
@app.route('/api/volatility-hawkes/analyze', methods=['POST'])
def analyze_hawkes():
    """Analyze volatility using Hawkes process"""
    try:
        from volatility_hawkes.hawkes import hawkes_strategy

        data = request.json
        df = pd.DataFrame(data['candles'])

        signals = hawkes_strategy(df)

        return jsonify({
            'success': True,
            'data': {'signals': signals}
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# MCPT (Monte Carlo Permutation Tests) Module
@app.route('/api/mcpt/test', methods=['POST'])
def run_mcpt():
    """Run Monte Carlo permutation test on strategy"""
    try:
        data = request.json
        df = pd.DataFrame(data['candles'])
        strategy_type = data.get('strategy', 'donchian')
        n_permutations = data.get('n_permutations', 1000)

        # Import and run MCPT
        from mcpt.mcpt_runner import run_permutation_test

        results = run_permutation_test(df, strategy_type, n_permutations)

        return jsonify({
            'success': True,
            'data': results
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Health check
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok', 'message': 'Technical Analysis API is running'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
