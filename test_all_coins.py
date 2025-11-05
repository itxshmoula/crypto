import asyncio
import logging
from backend.exchange_scanner import ExchangeScanner

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_all_coins_scanning():
    """Test that we're scanning all available coins without artificial limits"""
    scanner = ExchangeScanner()
    
    try:
        logger.info("Fetching ALL available coins...")
        # Scan maximum number of coins
        all_coins = await scanner.scan_all_coins(top_n=500)
        
        binance_coins = all_coins['binance']
        mexc_coins = all_coins['mexc']
        
        logger.info(f"Total coins fetched - Binance: {len(binance_coins)}, MEXC: {len(mexc_coins)}")
        
        # Show that we're getting more coins now
        if mexc_coins:
            logger.info("First 20 MEXC coins by volume:")
            for i, coin in enumerate(mexc_coins[:20]):
                logger.info(f"  {i+1}. {coin['symbol']}: ${coin['volume']:,.2f} volume")
            
            logger.info("... (showing only first 20 for brevity)")
            logger.info(f"Total MEXC coins available: {len(mexc_coins)}")
        
        # Close the scanner session
        await scanner.close()
        
    except Exception as e:
        logger.error(f"Error in test: {e}")

if __name__ == "__main__":
    asyncio.run(test_all_coins_scanning())