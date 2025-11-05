import asyncio
from simple_app import fetch_real_data_async

async def test():
    data = await fetch_real_data_async()
    print(f"Retrieved {len(data)} signals")
    if data:
        print("First signal:", data[0])

if __name__ == "__main__":
    asyncio.run(test())