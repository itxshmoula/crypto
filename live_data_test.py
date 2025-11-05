import asyncio
import logging
from backend.exchange_scanner import ExchangeScanner

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_live_data():
    """Test function to fetch live data from exchanges"""
    scanner = ExchangeScanner()
    
    try:
        logger.info("Fetching Binance symbols...")
        binance_symbols = await scanner.fetch_binance_symbols()
        logger.info(f"Found {len(binance_symbols)} Binance USDT pairs")
        
        if binance_symbols:
            logger.info("Top 5 Binance symbols by volume:")
            for i, symbol in enumerate(binance_symbols[:5]):
                logger.info(f"  {i+1}. {symbol['symbol']}: ${symbol['volume']:,.2f} volume, ${symbol['price']:.2f} price, {symbol['priceChange']:.2f}% change")
        
        logger.info("\nFetching MEXC symbols...")
        mexc_symbols = await scanner.fetch_mexc_symbols()
        logger.info(f"Found {len(mexc_symbols)} MEXC USDT pairs")
        
        if mexc_symbols:
            logger.info("Top 5 MEXC symbols by volume:")
            for i, symbol in enumerate(mexc_symbols[:5]):
                logger.info(f"  {i+1}. {symbol['symbol']}: ${symbol['volume']:,.2f} volume, ${symbol['price']:.2f} price, {symbol['priceChange']:.2f}% change")
        
        # Test klines fetch for a popular pair
        if binance_symbols:
            test_symbol = binance_symbols[0]['symbol']
            logger.info(f"\nFetching klines for {test_symbol} from Binance...")
            klines = await scanner.fetch_klines('binance', test_symbol, interval='5m', limit=10)
            if klines:
                logger.info(f"Retrieved {len(klines)} klines for {test_symbol}")
                logger.info(f"Latest close price: {klines[-1][4]}")
            else:
                logger.info(f"No klines retrieved for {test_symbol}")
        
        if mexc_symbols:
            test_symbol = mexc_symbols[0]['symbol']
            logger.info(f"\nFetching klines for {test_symbol} from MEXC...")
            klines = await scanner.fetch_klines('mexc', test_symbol, interval='5m', limit=10)
            if klines:
                logger.info(f"Retrieved {len(klines)} klines for {test_symbol}")
                logger.info(f"Latest close price: {klines[-1][4]}")
            else:
                logger.info(f"No klines retrieved for {test_symbol}")
        
        # Close the scanner session
        await scanner.close()
        
    except Exception as e:
        logger.error(f"Error in test: {e}")

if __name__ == "__main__":
    logger.info("Starting live data test...")
    asyncio.run(test_live_data())
    logger.info("Live data test completed.")