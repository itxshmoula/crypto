import asyncio
import logging
from backend.exchange_scanner import ExchangeScanner

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_enhanced_scanning():
    """Test the enhanced scanning that includes more coins"""
    scanner = ExchangeScanner()
    
    try:
        logger.info("Fetching coins with enhanced scanning...")
        # Scan more coins (increased from 80 to 200)
        all_coins = await scanner.scan_all_coins(top_n=200)
        
        binance_coins = all_coins['binance']
        mexc_coins = all_coins['mexc']
        
        logger.info(f"Scanning {len(binance_coins)} Binance coins and {len(mexc_coins)} MEXC coins")
        
        # Show top coins
        if mexc_coins:
            logger.info("Top 10 MEXC coins by volume:")
            for i, coin in enumerate(mexc_coins[:10]):
                logger.info(f"  {i+1}. {coin['symbol']}: ${coin['volume']:,.2f} volume, ${coin['price']:.2f} price")
        
        # Show coins with lower volume that are now included
        if len(mexc_coins) > 50:
            logger.info("Additional MEXC coins now included (51-60):")
            for i, coin in enumerate(mexc_coins[50:60], 51):
                logger.info(f"  {i}. {coin['symbol']}: ${coin['volume']:,.2f} volume, ${coin['price']:.2f} price")
        
        # Close the scanner session
        await scanner.close()
        
    except Exception as e:
        logger.error(f"Error in test: {e}")

if __name__ == "__main__":
    asyncio.run(test_enhanced_scanning())