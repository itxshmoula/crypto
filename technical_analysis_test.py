import asyncio
import logging
from backend.exchange_scanner import ExchangeScanner
from backend.technical_analysis import TechnicalAnalysis

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_live_technical_analysis():
    """Test function to fetch live data and perform technical analysis"""
    scanner = ExchangeScanner()
    technical = TechnicalAnalysis()
    
    try:
        logger.info("Fetching MEXC symbols...")
        mexc_symbols = await scanner.fetch_mexc_symbols()
        logger.info(f"Found {len(mexc_symbols)} MEXC USDT pairs")
        
        if mexc_symbols:
            # Get the top symbol by volume
            top_symbol = mexc_symbols[0]
            symbol_name = top_symbol['symbol']
            logger.info(f"Analyzing top symbol: {symbol_name}")
            
            # Fetch klines for technical analysis
            logger.info(f"Fetching klines for {symbol_name} from MEXC...")
            klines = await scanner.fetch_klines('mexc', symbol_name, interval='5m', limit=200)
            
            if klines:
                logger.info(f"Retrieved {len(klines)} klines for {symbol_name}")
                
                # Perform technical analysis
                logger.info("Performing technical analysis...")
                analysis = technical.analyze_klines(klines, symbol_name)
                
                if analysis:
                    logger.info("Technical Analysis Results:")
                    logger.info(f"  Symbol: {analysis['symbol']}")
                    logger.info(f"  Current Price: ${analysis['price']:.2f}")
                    logger.info(f"  EMA9: ${analysis['ema9']:.2f}")
                    logger.info(f"  EMA55: ${analysis['ema55']:.2f}")
                    logger.info(f"  EMA200: ${analysis['ema200']:.2f}")
                    logger.info(f"  RSI: {analysis['rsi']:.2f}")
                    logger.info(f"  MACD: {analysis['macd']:.4f}")
                    logger.info(f"  MACD Signal: {analysis['macd_signal']:.4f}")
                    logger.info(f"  Signal: {analysis['signal']}")
                    logger.info(f"  Signal Strength: {analysis['signal_strength']}")
                    logger.info(f"  Reasons: {analysis['reasons']}")
                else:
                    logger.info("Technical analysis returned no results")
            else:
                logger.info(f"No klines retrieved for {symbol_name}")
        
        # Close the scanner session
        await scanner.close()
        
    except Exception as e:
        logger.error(f"Error in test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    logger.info("Starting live technical analysis test...")
    asyncio.run(test_live_technical_analysis())
    logger.info("Live technical analysis test completed.")