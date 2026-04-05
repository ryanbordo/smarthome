import asyncio
from smartrent import async_login
import logging
import cv2
import time
import getpass
import asyncio

from .faces import is_image_match

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("smarthome")
logger.setLevel(logging.DEBUG)

def _get_lock(api):
    locks = api.get_locks()
    if not locks:
        logger.error("Failed to find smartrent locks")
        exit(1)

    if len(locks) > 1:
        logger.error(f"Found multiple smartrent locks: {locks}")

    return locks[0]

async def capture_image(cap):
    loop = asyncio.get_event_loop()
    while True:
        ret, frame = await loop.run_in_executor(None, cap.read)
        if ret:
            return frame

async def run_loop(lock):
    cap = cv2.VideoCapture(0)
    locked = lock.get_locked()
    logger.info(f"Door is initially {'locked' if locked else 'unlocked'}")
    try:
        if not cap.isOpened():
            logger.error("Failed to open primary capture device")
            exit(1)
        await asyncio.sleep(1)

        while True:
            locked = lock.get_locked()
            image = await capture_image(cap)
            is_match = is_image_match(image)
            if is_match == locked:
                logger.info(f"Found a face match. Door is being {'locked' if not locked else 'unlocked'}")
                await lock.async_set_locked(not locked)
                locked = not locked
                logger.info(f"Door is now {'locked' if locked else 'unlocked'}")

            await asyncio.sleep(1)
    finally:
        cap.release()

async def main():
    email = input("Please enter your email: ")
    password = getpass.getpass("Please enter your password: ")

    api = await async_login(email, password)
    
    logger.info("Successfully logged into Smartrent")

    lock = _get_lock(api)
    await run_loop(lock)

asyncio.run(main())
