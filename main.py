import asyncio
from smartrent import async_login
import logging
import cv2

logger = logging.Logger("smarthome")


def _get_lock(api):
    locks = api.get_locks()
    if not locks:
        logger.error("Failed to find smartrent locks")
        exit(1)

    if len(locks) > 1:
        logger.error(f"Found multiple smartrent locks: {locks}")

    return locks[0]


def capture_image(cap):
    while True:
        ret, frame = cap.read()
        if ret:
            return frame


async def main():
    email = input("Please enter your email: ")
    password = input("Please enter your password: ")
    api = await async_login(email, password)
    lock = _get_lock(api)

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        logger.error("Failed to open primary capture device")
        exit(1)

    image = capture_image(cap)
    cap.release()


asyncio.run(main())
