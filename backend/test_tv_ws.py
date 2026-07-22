import asyncio
import logging
from ingestors.tv_ws_ingestor import TVWSIngestor

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

async def main():
    print("--- Starting TVWSIngestor Test ---")
    ingestor = TVWSIngestor(symbols=["OANDA:EURUSD"])
    
    # Run for 15 seconds to grab some ticks
    task = asyncio.create_task(ingestor.run())
    
    await asyncio.sleep(15)
    
    print("--- Shutting down test ---")
    await ingestor.transport.disconnect()
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass

if __name__ == "__main__":
    asyncio.run(main())
