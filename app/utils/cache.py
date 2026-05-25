import json
import redis
from typing import Optional, Any

try:
    redis_client = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)
    redis_client.ping()
    REDIS_ENABLED = True
except Exception:
    REDIS_ENABLED = False
    redis_client = None


def cache_get(key: str) -> Optional[Any]:
    if not REDIS_ENABLED:
        return None
    try:
        data = redis_client.get(key)
        return json.loads(data) if data else None
    except Exception:
        return None


def cache_set(key: str, value: Any, ttl: int = 3600) -> bool:
    if not REDIS_ENABLED:
        return False
    try:
        redis_client.setex(key, ttl, json.dumps(value))
        return True
    except Exception:
        return False


def cache_delete(key: str) -> bool:
    if not REDIS_ENABLED:
        return False
    try:
        redis_client.delete(key)
        return True
    except Exception:
        return False
