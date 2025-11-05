import asyncio
import logging
from backend.exchange_scanner import ExchangeScanner

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def check_total_coins():
    """Check how many coins are available on each exchange"""
    scanner = ExchangeScanner()
    
    try:
        logger.info("Fetching all Binance symbols...")
        binance_symbols = await scanner.fetch_binance_symbols()
        logger.info(f"Total Binance USDT pairs: {len(binance_symbols)}")
        
        logger.info("Fetching all MEXC symbols...")
        mexc_symbols = await scanner.fetch_mexc_symbols()
        logger.info(f"Total MEXC USDT pairs: {len(mexc_symbols)}")
        
        if mexc_symbols:
            logger.info("Top 10 MEXC symbols by volume:")
            for i, symbol in enumerate(mexc_symbols[:10]):
                logger.info(f"  {i+1}. {symbol['symbol']}: ${symbol['volume']:,.2f} volume")
        
        # Check how many coins have significant volume
        mexc_high_volume = [s for s in mexc_symbols if s['volume'] > 1000000]  # $1M+
        logger.info(f"MEXC coins with >$1M volume: {len(mexc_high_volume)}")
        
        mexc_medium_volume = [s for s in mexc_symbols if s['volume'] > 100000]  # $100K+
        logger.info(f"MEXC coins with >$100K volume: {len(mexc_medium_volume)}")
        
        # Close the scanner session
        await scanner.close()
        
    except Exception as e:
        logger.error(f"Error in check: {e}")

if __name__ == "__main__":
    asyncio.run(check_total_coins())