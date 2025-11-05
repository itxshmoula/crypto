import asyncio
from backend.exchange_scanner import ExchangeScanner

async def test_exchange():
    scanner = ExchangeScanner()
    try:
        print("Fetching Binance symbols...")
        binance_symbols = await scanner.fetch_binance_symbols()
        print(f"Found {len(binance_symbols)} Binance symbols")
        
        if binance_symbols:
            print(f"First few Binance symbols: {binance_symbols[:3]}")
        
        print("Fetching MEXC symbols...")
        mexc_symbols = await scanner.fetch_mexc_symbols()
        print(f"Found {len(mexc_symbols)} MEXC symbols")
        
        if mexc_symbols:
            print(f"First few MEXC symbols: {mexc_symbols[:3]}")
            
        print("Scanning all coins...")
        all_coins = await scanner.scan_all_coins(top_n=10)
        print(f"All coins: {all_coins}")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        await scanner.close()

if __name__ == "__main__":
    asyncio.run(test_exchange())