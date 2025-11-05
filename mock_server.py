from flask import Flask, jsonify
import json
from datetime import datetime, timedelta

app = Flask(__name__)

# Mock data to simulate crypto signals
mock_signals = [
    {
        "id": 1,
        "symbol": "BTCUSDT",
        "exchange": "mexc",
        "signal_type": "LONG",
        "strategy_name": "ema_bos_momentum",
        "price": 43250.50,
        "entry_price": 43250.50,
        "stop_loss": 42100.00,
        "take_profit": 45500.00,
        "rsi": 45.3,
        "ema9": 42900.25,
        "ema55": 41800.75,
        "ema200": 40100.50,
        "macd": 125.5,
        "macd_signal": 85.2,
        "bb_upper": 44100.75,
        "bb_lower": 41900.25,
        "atr": 850.25,
        "volume_change": 15.7,
        "strength": 8.2,
        "confidence": 0.85,
        "reasons": "Bullish EMA alignment (9>55>200); RSI in bullish zone; MACD bullish crossover; High volume (+15.7%)",
        "bos_detected": True,
        "timeframe_1h": "BULLISH",
        "timeframe_4h": "BULLISH",
        "timeframe_1d": "BULLISH",
        "onchain_available": False,
        "is_closed": False,
        "created_at": (datetime.utcnow() - timedelta(minutes=5)).isoformat()
    },
    {
        "id": 2,
        "symbol": "ETHUSDT",
        "exchange": "mexc",
        "signal_type": "LONG",
        "strategy_name": "ema_bos_momentum",
        "price": 2580.75,
        "entry_price": 2580.75,
        "stop_loss": 2495.50,
        "take_profit": 2720.25,
        "rsi": 52.1,
        "ema9": 2550.25,
        "ema55": 2480.50,
        "ema200": 2390.75,
        "macd": 45.2,
        "macd_signal": 32.7,
        "bb_upper": 2650.50,
        "bb_lower": 2490.25,
        "atr": 65.75,
        "volume_change": 22.3,
        "strength": 7.5,
        "confidence": 0.78,
        "reasons": "Price above key EMAs; MACD bullish crossover; High volume (+22.3%)",
        "bos_detected": False,
        "timeframe_1h": "BULLISH",
        "timeframe_4h": "NEUTRAL",
        "timeframe_1d": "BULLISH",
        "onchain_available": False,
        "is_closed": False,
        "created_at": (datetime.utcnow() - timedelta(minutes=12)).isoformat()
    },
    {
        "id": 3,
        "symbol": "SOLUSDT",
        "exchange": "mexc",
        "signal_type": "SHORT",
        "strategy_name": "ema_bos_momentum",
        "price": 98.45,
        "entry_price": 98.45,
        "stop_loss": 102.50,
        "take_profit": 92.75,
        "rsi": 72.3,
        "ema9": 99.25,
        "ema55": 101.50,
        "ema200": 105.75,
        "macd": -18.5,
        "macd_signal": -12.3,
        "bb_upper": 103.25,
        "bb_lower": 91.75,
        "atr": 3.85,
        "volume_change": 35.7,
        "strength": -6.8,
        "confidence": 0.72,
        "reasons": "Bearish EMA alignment (9<55<200); RSI overbought (72.3); MACD bearish crossover",
        "bos_detected": True,
        "timeframe_1h": "BEARISH",
        "timeframe_4h": "BEARISH",
        "timeframe_1d": "NEUTRAL",
        "onchain_available": False,
        "is_closed": False,
        "created_at": (datetime.utcnow() - timedelta(minutes=18)).isoformat()
    }
]

@app.route('/')
def index():
    # Serve the existing index.html
    with open('templates/index.html', 'r') as f:
        return f.read()

@app.route('/api/signals')
def get_signals():
    return jsonify({
        'exchange_signals': mock_signals,
        'onchain_signals': [],
        'total': len(mock_signals)
    })

@app.route('/api/signals/filtered')
def get_filtered_signals():
    # For simplicity, return all signals (in a real app, we would filter)
    return jsonify({
        'signals': mock_signals,
        'total': len(mock_signals)
    })

@app.route('/api/stats')
def get_stats():
    stats = {
        "total_signals": len(mock_signals),
        "open_signals": len(mock_signals),
        "closed_signals": 0,
        "winning_signals": 2,
        "losing_signals": 1,
        "win_rate": 66.67,
        "signals_24h": len(mock_signals)
    }
    
    last_scan_data = {
        'binance_scanned': 0,
        'mexc_scanned': 200,
        'signals_found': len(mock_signals),
        'timestamp': datetime.utcnow().isoformat()
    }
    
    return jsonify({
        'stats': stats,
        'last_scan': last_scan_data,
        'scan_in_progress': False
    })

if __name__ == '__main__':
    print("Starting mock Crypto Signal Dashboard server...")
    print("Access the dashboard at: http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)