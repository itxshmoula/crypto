from flask import Flask, render_template, jsonify, request
from apscheduler.schedulers.background import BackgroundScheduler
from backend.exchange_scanner import ExchangeScanner
from backend.technical_analysis import TechnicalAnalysis
from backend.onchain_analysis import OnChainAnalysis
from backend.signal_detector import SignalDetector
from backend.db_storage import DatabaseStorage
from backend.bos_detector import BOSDetector
from backend.multi_timeframe import MultiTimeframeAnalysis
from backend.strategy_engine import StrategyEngine
from backend.notifications import NotificationManager
from models import init_db
import asyncio
import logging
import os
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or "crypto-dashboard-secret-key-2025"

# Initialize database
init_db(app)

storage = DatabaseStorage()
scanner = ExchangeScanner()
technical = TechnicalAnalysis()
onchain = OnChainAnalysis()
signal_detector = SignalDetector(storage)
bos_detector = BOSDetector()
multi_timeframe = MultiTimeframeAnalysis(scanner, technical)
strategy_engine = StrategyEngine()
notification_manager = NotificationManager()

scheduler = BackgroundScheduler()
scan_in_progress = False


async def analyze_coin(exchange: str, symbol_data: dict):
    """Analyze a single coin with advanced features"""
    try:
        symbol = symbol_data.get('symbol')
        
        # Fetch klines and ticker data (5m for faster signals)
        klines = await scanner.fetch_klines(exchange, symbol, interval='5m')
        ticker = await scanner.fetch_ticker_24h(exchange, symbol)
        
        if not klines or not ticker:
            return None
        
        # Perform technical analysis
        analysis = technical.analyze_klines(klines, symbol)
        
        if not analysis:
            return None
        
        analysis['exchange'] = exchange
        
        # Detect Break of Structure (BOS)
        bos_result = bos_detector.detect_bos(klines, analysis['price'])
        
        # Multi-timeframe analysis (only for strong signals to save API calls)
        timeframe_data = {}
        if abs(analysis.get('signal_strength', 0)) >= 3:
            timeframe_data = await multi_timeframe.analyze_multiple_timeframes(exchange, symbol)
        
        # Execute custom strategy (EMA 9/200 + BOS + Momentum)
        strategy_config = {'name': 'ema_bos_momentum'}
        strategy_result = strategy_engine.execute_strategy(
            strategy_config,
            analysis,
            bos_result,
            timeframe_data
        )
        
        # Use strategy result if it's stronger than basic signal
        if abs(strategy_result.get('strength', 0)) > abs(analysis.get('signal_strength', 0)):
            analysis['signal'] = strategy_result['type']
            analysis['signal_strength'] = strategy_result['strength']
            analysis['reasons'] = '; '.join(strategy_result['reasons'])
            analysis['strategy_name'] = strategy_result.get('strategy')
        
        # Calculate stop-loss and take-profit using ATR with volatility adjustment
        if analysis['signal'] != 'NEUTRAL' and analysis.get('atr'):
            risk_levels = strategy_engine.calculate_stop_loss_take_profit(
                analysis['signal'],
                analysis['price'],
                analysis['atr'],
                timeframe='5m'  # Current base timeframe
            )
            analysis['stop_loss'] = risk_levels['stop_loss']
            analysis['take_profit'] = risk_levels['take_profit']
            analysis['risk_reward_ratio'] = risk_levels.get('risk_reward_ratio')
        
        # Add BOS data to analysis
        analysis['bos_detected'] = bos_result.get('detected', False)
        if bos_result.get('detected'):
            analysis['reasons'] = f"{analysis.get('reasons', '')}; {bos_result.get('description', '')}"
        
        # Add timeframe data
        if timeframe_data.get('timeframes'):
            analysis['timeframe_1h'] = timeframe_data['timeframes'].get('1h')
            analysis['timeframe_4h'] = timeframe_data['timeframes'].get('4h')
            analysis['timeframe_1d'] = timeframe_data['timeframes'].get('1d')
        
        # Combine with on-chain analysis (placeholder for now)
        onchain_data = None
        
        # Combine signals
        combined_signal = signal_detector.combine_signals(analysis, onchain_data)
        
        # Process and store if it's a new actionable signal
        if combined_signal:
            signal_detector.process_and_store_signal(combined_signal)
            
            # Create notification for strong signals
            if notification_manager.should_notify(combined_signal):
                notification_manager.create_notification(combined_signal)
        
        return combined_signal
        
    except Exception as e:
        logger.error(f"Error analyzing {symbol_data.get('symbol')} on {exchange}: {e}")
        return None


async def scan_exchanges():
    """Main scanning function"""
    global scan_in_progress
    
    if scan_in_progress:
        logger.info("Scan already in progress, skipping...")
        return
    
    scan_in_progress = True
    logger.info("Starting exchange scan...")
    
    try:
        # Fetch more coins by liquidity (increased from 80 to 200)
        all_coins = await scanner.scan_all_coins(top_n=200)
        
        binance_coins = all_coins['binance']
        mexc_coins = all_coins['mexc']
        
        logger.info(f"Scanning {len(binance_coins)} high-liquidity Binance coins and {len(mexc_coins)} MEXC coins")
        
        # Analyze Binance coins
        binance_tasks = [analyze_coin('binance', coin) for coin in binance_coins]
        binance_results = await asyncio.gather(*binance_tasks, return_exceptions=True)
        
        # Analyze MEXC coins
        mexc_tasks = [analyze_coin('mexc', coin) for coin in mexc_coins]
        mexc_results = await asyncio.gather(*mexc_tasks, return_exceptions=True)
        
        # Count signals found
        signals_found = sum(1 for r in binance_results + mexc_results if r and not isinstance(r, Exception))
        
        # Record scan
        storage.add_scan_record({
            'binance_scanned': len(binance_coins),
            'mexc_scanned': len(mexc_coins),
            'signals_found': signals_found
        })
        
        logger.info(f"Scan complete. Found {signals_found} potential signals")
        
    except Exception as e:
        logger.error(f"Error during scan: {e}")
    
    finally:
        scan_in_progress = False


def scheduled_scan():
    """Wrapper for scheduler"""
    with app.app_context():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(scan_exchanges())
        loop.close()


def scheduled_price_check():
    """Wrapper for price monitoring scheduler"""
    with app.app_context():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(check_prices())
        loop.close()


async def check_prices():
    """Check current prices against TP/SL levels for active signals"""
    try:
        logger.info("Starting price check for active signals...")
        
        # Get all active signals
        active_signals = storage.get_recent_signals(limit=1000)
        
        if not active_signals:
            logger.info("No active signals to monitor")
            return
        
        logger.info(f"Checking {len(active_signals)} active signals")
        
        # Group signals by exchange for efficient API calls
        signals_by_exchange = {}
        for signal in active_signals:
            if not signal.get('is_closed') and signal.get('stop_loss') and signal.get('take_profit'):
                exchange = signal['exchange']
                if exchange not in signals_by_exchange:
                    signals_by_exchange[exchange] = []
                signals_by_exchange[exchange].append(signal)
        
        # Check prices for each exchange
        for exchange, signals in signals_by_exchange.items():
            await check_signals_for_exchange(exchange, signals)
            
    except Exception as e:
        logger.error(f"Error during price check: {e}")


async def check_signals_for_exchange(exchange: str, signals: list):
    """Check signals for a specific exchange"""
    try:
        # Get current prices for all symbols in this exchange
        symbol_prices = {}
        
        # Fetch current prices for all symbols in parallel
        price_tasks = []
        for signal in signals:
            symbol = signal['symbol']
            if symbol not in symbol_prices:
                price_tasks.append(get_current_price(exchange, symbol))
        
        # Execute all price fetch tasks
        price_results = await asyncio.gather(*price_tasks, return_exceptions=True)
        
        # Process results
        for result in price_results:
            if isinstance(result, tuple) and len(result) == 2:
                symbol, price = result
                if price is not None:
                    symbol_prices[symbol] = price
        
        # Check each signal against current prices
        for signal in signals:
            symbol = signal['symbol']
            if symbol in symbol_prices:
                current_price = symbol_prices[symbol]
                await evaluate_signal(signal, current_price)
                
    except Exception as e:
        logger.error(f"Error checking signals for exchange {exchange}: {e}")


async def get_current_price(exchange: str, symbol: str):
    """Get current price for a symbol"""
    try:
        ticker = await scanner.fetch_ticker_24h(exchange, symbol)
        if ticker and 'lastPrice' in ticker:
            return symbol, float(ticker['lastPrice'])
        return symbol, None
    except Exception as e:
        logger.error(f"Error fetching price for {symbol} on {exchange}: {e}")
        return symbol, None


async def evaluate_signal(signal: dict, current_price: float):
    """Evaluate if a signal's TP/SL levels have been hit"""
    try:
        signal_id = signal['id']
        signal_type = signal['signal_type']
        stop_loss = signal['stop_loss']
        take_profit = signal['take_profit']
        entry_price = signal.get('entry_price', signal['price'])
        
        logger.debug(f"Checking {signal_type} signal {signal_id} for {signal['symbol']}: "
                    f"Entry: {entry_price}, Current: {current_price}, "
                    f"SL: {stop_loss}, TP: {take_profit}")
        
        should_close = False
        
        # For LONG signals
        if signal_type == 'LONG':
            # Check if stop loss is hit (price went below stop loss)
            if current_price <= stop_loss:
                logger.info(f"LONG signal {signal_id} hit STOP LOSS for {signal['symbol']} "
                           f"at {current_price} (SL: {stop_loss})")
                should_close = True
            # Check if take profit is hit (price went above take profit)
            elif current_price >= take_profit:
                logger.info(f"LONG signal {signal_id} hit TAKE PROFIT for {signal['symbol']} "
                           f"at {current_price} (TP: {take_profit})")
                should_close = True
        
        # For SHORT signals
        elif signal_type == 'SHORT':
            # Check if stop loss is hit (price went above stop loss)
            if current_price >= stop_loss:
                logger.info(f"SHORT signal {signal_id} hit STOP LOSS for {signal['symbol']} "
                           f"at {current_price} (SL: {stop_loss})")
                should_close = True
            # Check if take profit is hit (price went below take profit)
            elif current_price <= take_profit:
                logger.info(f"SHORT signal {signal_id} hit TAKE PROFIT for {signal['symbol']} "
                           f"at {current_price} (TP: {take_profit})")
                should_close = True
        
        # Close signal if TP/SL hit
        if should_close:
            success = storage.close_signal(signal_id, current_price)
            if success:
                logger.info(f"Successfully closed signal {signal_id} at price {current_price}")
                # Create notification for hit TP/SL
                notification_manager.create_notification({
                    'symbol': signal['symbol'],
                    'signal_type': signal_type,
                    'message': f"Signal hit {'Take Profit' if current_price >= take_profit or current_price <= take_profit else 'Stop Loss'} at {current_price}",
                    'price': current_price,
                    'strength': signal['strength']
                })
            else:
                logger.error(f"Failed to close signal {signal_id}")
                
    except Exception as e:
        logger.error(f"Error evaluating signal {signal.get('id')}: {e}")


@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')


@app.route('/api/signals')
def get_signals():
    """API endpoint to get all signals"""
    signals = storage.get_recent_signals(limit=100)
    
    # Separate by type
    exchange_signals = [s for s in signals if not s.get('onchain_available')]
    onchain_signals = [s for s in signals if s.get('onchain_available')]
    
    return jsonify({
        'exchange_signals': exchange_signals,
        'onchain_signals': onchain_signals,
        'total': len(signals)
    })


@app.route('/api/stats')
def get_stats():
    """API endpoint to get statistics"""
    stats = storage.get_stats()
    scan_history = storage.get_scan_history(limit=1)
    
    return jsonify({
        'stats': stats,
        'last_scan': scan_history[-1] if scan_history else None,
        'scan_in_progress': scan_in_progress
    })


@app.route('/api/scan/trigger')
def trigger_scan():
    """Manually trigger a scan"""
    if scan_in_progress:
        return jsonify({'status': 'already_running'})
    
    # Run scan in background
    import threading
    thread = threading.Thread(target=scheduled_scan)
    thread.start()
    
    return jsonify({'status': 'started'})


@app.route('/api/signals/filtered')
def get_filtered_signals():
    """API endpoint to get filtered signals"""
    filters = {
        'exchange': request.args.get('exchange'),
        'signal_type': request.args.get('signal_type'),
        'strategy_name': request.args.get('strategy'),
        'min_strength': float(request.args.get('min_strength', 8)),
        'bos_only': request.args.get('bos_only') == 'true',
        'onchain_only': request.args.get('onchain_only') == 'true',
        'include_closed': request.args.get('include_closed', 'true') == 'true',
        'limit': int(request.args.get('limit', 100))
    }
    
    signals = storage.get_filtered_signals(filters)
    return jsonify({'signals': signals, 'total': len(signals)})


@app.route('/api/strategies', methods=['GET'])
def get_strategies():
    """Get all custom strategies"""
    strategies = storage.get_all_strategies()
    return jsonify({'strategies': strategies})


@app.route('/api/strategies', methods=['POST'])
def create_strategy():
    """Create a new custom strategy"""
    data = request.json
    strategy = storage.create_custom_strategy(data)
    
    if strategy:
        return jsonify({'success': True, 'strategy': storage._strategy_to_dict(strategy)})
    else:
        return jsonify({'success': False, 'error': 'Failed to create strategy'}), 400


@app.route('/api/strategies/<int:strategy_id>', methods=['PUT'])
def update_strategy(strategy_id):
    """Update a custom strategy"""
    data = request.json
    success = storage.update_strategy(strategy_id, data)
    
    return jsonify({'success': success})


@app.route('/api/strategies/<int:strategy_id>', methods=['DELETE'])
def delete_strategy(strategy_id):
    """Delete a custom strategy"""
    success = storage.delete_strategy(strategy_id)
    
    return jsonify({'success': success})


@app.route('/api/signals/<int:signal_id>/close', methods=['POST'])
def close_signal(signal_id):
    """Close a signal and record performance"""
    data = request.json
    exit_price = data.get('exit_price')
    
    if not exit_price:
        return jsonify({'success': False, 'error': 'exit_price required'}), 400
    
    storage.close_signal(signal_id, exit_price)
    return jsonify({'success': True})


@app.route('/api/notifications')
def get_notifications():
    """Get pending notifications"""
    notifications = notification_manager.get_pending_notifications()
    stats = notification_manager.get_notification_stats()
    
    return jsonify({
        'notifications': notifications,
        'stats': stats
    })


@app.route('/api/notifications/<notification_id>/read', methods=['POST'])
def mark_notification_read(notification_id):
    """Mark a notification as read"""
    notification_manager.mark_as_read(notification_id)
    return jsonify({'success': True})


@app.route('/api/performance/stats')
def get_performance_stats():
    """Get overall performance statistics"""
    stats = storage.get_stats()
    
    # Get strategy-specific stats
    strategies = storage.get_all_strategies()
    
    return jsonify({
        'overall': stats,
        'strategies': strategies
    })


def init_schedulers():
    """Start background schedulers for scans and TP/SL monitoring"""
    try:
        scheduler.add_job(scheduled_scan, 'interval', minutes=5, id='crypto_scan', replace_existing=True)
        scheduler.add_job(scheduled_price_check, 'interval', minutes=1, id='price_monitor', replace_existing=True)
        scheduler.start()
        logger.info("Schedulers started successfully")
        # Run initial scan once at startup
        logger.info("Running initial scan...")
        scheduled_scan()
    except Exception as e:
        logger.error(f"Failed to start schedulers: {e}")


if __name__ == '__main__':
    # Start background tasks and app (dev/local)
    init_schedulers()
    
    # Start Flask app
    app.run(host='0.0.0.0', port=5000, debug=False)
