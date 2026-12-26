"""Simple Redis-backed sliding-window rate limiter."""
import time

import redis as redis_lib

from app.config.settings import settings

_redis = redis_lib.from_url(settings.REDIS_URL)

def check_rate_limit(client_id: str) -> None:
    key = f'rl:{client_id}'
    window = settings.RATE_LIMIT_WINDOW_SECONDS
    limit = settings.RATE_LIMIT_REQUESTS
    now = int(time.time())
    pipe = _redis.pipeline()
    pipe.zadd(key, {str(now): now})
    pipe.zremrangebyscore(key, 0, now - window)
    pipe.zcard(key)
    pipe.expire(key, window)
    _, _, count, _ = pipe.execute()
    if count > limit:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail='Rate limit exceeded.')