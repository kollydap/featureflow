import json
import logging
import threading
import time

import redis

from featureflow import cache as flag_cache
from featureflow.conf import featureflow_settings

logger = logging.getLogger(__name__)

CHANNEL = "featureflow:flags"


def publish_flag(flag_data: dict):
    try:
        r = redis.Redis.from_url(featureflow_settings.REDIS_URL)
        r.publish(CHANNEL, json.dumps(flag_data))
    except Exception:
        logger.warning("FeatureFlow: could not publish flag update to Redis.")


def _subscriber_loop():
    backoff = 1
    while True:
        try:
            r = redis.Redis.from_url(featureflow_settings.REDIS_URL)
            pubsub = r.pubsub()
            pubsub.subscribe(CHANNEL)
            logger.info("FeatureFlow: Redis subscriber connected.")
            backoff = 1

            for message in pubsub.listen():
                if message["type"] != "message":
                    continue
                try:
                    data = json.loads(message["data"])
                    action = data.get("_action")
                    if action == "delete":
                        flag_cache.delete_flag(data.get("key", ""))
                    else:
                        flag_cache.set_flag(data)
                except Exception:
                    logger.exception("FeatureFlow: error processing pub/sub message.")
        except Exception:
            logger.warning(
                "FeatureFlow: Redis subscriber disconnected. Retrying in %ds.", backoff
            )
            time.sleep(backoff)
            backoff = min(backoff * 2, 60)


def start_subscriber():
    t = threading.Thread(target=_subscriber_loop, daemon=True, name="featureflow-subscriber")
    t.start()
    return t
