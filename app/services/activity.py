import asyncio
import time
import os

from app.config import settings
from app.services.logger import logger

last_activity = time.monotonic()


def track_activity():
    global last_activity

    last_activity = time.monotonic()
    logger.info( "Activity at %s", last_activity)
    return last_activity

async def idle_shutdown():
    if settings.idle_timeout <= 0 :
        logger.info("Auto shutdown disabled")
        return
    
    logger.info("Auto shutdown in %s seconds", settings.idle_timeout)
    while True:
        await asyncio.sleep(5)
        timeSinceLastActivity = time.monotonic() - last_activity
        if timeSinceLastActivity >= settings.idle_timeout:
            logger.info( "No activity for %s seconds, shutting down...", settings.idle_timeout)
            os._exit(0)
        else:
            logger.info( "Server is active, last activity %.2f seconds ago", timeSinceLastActivity)
