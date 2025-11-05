import asyncio
import logging
from datetime import datetime
from backend.exchange_scanner import ExchangeScanner
from backend.technical_analysis import TechnicalAnalysis

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def run_live_dashboard():
    """Run a live dashboard that shows top signals"""
    scanner = ExchangeScanner()
    technical = TechnicalAnalysis()
    
    try:
        print("=" * 80)
        print("CRYPTO SIGNAL DASHBOARD - LIVE DATA")
        print("=" * 80)
        print(f"Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Fetch top symbols from MEXC
        print("Fetching live data from MEXC exchange...")
        mexc_symbols = await scanner.fetch_mexc_symbols()
        print(f"Found {len(mexc_symbols)} trading pairs")
        print()
        
        if not mexc_symbols:
            print("No symbols found. Exiting.")
            return
        
        # Analyze top 5 symbols by volume
        print("Analyzing top 5 symbols by volume:")
        print("-" * 80)
        
        for i, symbol_data in enumerate(mexc_symbols[:5]):
            symbol_name = symbol_data['symbol']
            volume = symbol_data['volume']
            price = symbol_data['price']
            price_change = symbol_data['priceChange']
            
            print(f"{i+1}. {symbol_name}")
            print(f"   Price: ${price:.2f} ({price_change:+.2f}%)")
            print(f"   Volume: ${volume:,.0f}")
            
            # Fetch klines for technical analysis
            klines = await scanner.fetch_klines('mexc', symbol_name, interval='5m', limit=200)
            
            if klines and len(klines) >= 50:  # Need minimum data for analysis
                # Perform technical analysis
                analysis = technical.analyze_klines(klines, symbol_name)
                
                if analysis:
                    signal = analysis['signal']
                    strength = analysis['signal_strength']
                    reasons = analysis['reasons']
                    
                    # Color coding for signals
                    if signal == 'LONG':
                        signal_display = f"🟢 LONG (Strength: {strength})"
                    elif signal == 'SHORT':
                        signal_display = f"🔴 SHORT (Strength: {strength})"
                    else:
                        signal_display = f"⚪ NEUTRAL (Strength: {strength})"
                    
                    print(f"   Signal: {signal_display}")
                    print(f"   RSI: {analysis['rsi']:.2f} | MACD: {analysis['macd']:.4f} | EMA9: ${analysis['ema9']:.2f}")
                    print(f"   Reasons: {reasons}")
                else:
                    print("   Signal: ⚪ NEUTRAL (Insufficient data)")
            else:
                print("   Signal: ⚪ NEUTRAL (Insufficient data)")
            
            print()
        
        # Close the scanner session
        await scanner.close()
        
        print("=" * 80)
        print("Dashboard update complete. This is LIVE data from MEXC exchange.")
        print("=" * 80)
        
    except Exception as e:
        logger.error(f"Error in dashboard: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(run_live_dashboard())