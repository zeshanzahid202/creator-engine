"""
UniEraX Creator Engine — Standalone Worker CLI Entrypoint
Run as: python -m apps.worker.main
"""

import sys
import os
import asyncio
import logging

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from apps.worker.services.worker_service import worker_service

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s : %(message)s"
)
logger = logging.getLogger("unierax.worker.cli")

async def main():
    logger.info("Initializing UniEraX Video Processing Worker...")
    await worker_service.start()
    try:
        while True:
            await asyncio.sleep(3600)
    except (KeyboardInterrupt, asyncio.CancelledError):
        logger.info("Shutting down worker...")
        await worker_service.stop()

if __name__ == "__main__":
    asyncio.run(main())
