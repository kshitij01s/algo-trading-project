# utils/redis_client.py
import redis
import json
from config import REDIS_URL

_r = None

def client():
    global _r
    if _r is None:
        _r = redis.from_url(REDIS_URL, decode_responses=True)
    return _r

def publish_signal(channel: str, payload: dict):
    r = client()
    r.publish(channel, json.dumps(payload))
