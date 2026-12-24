import time
from collections import deque
from datetime import timedelta

# Sliding window rate limiter
class Ratelimiter:
    def __init__(self, max_limit=5, window=timedelta(minutes=1)):
        self.max_limit = max_limit
        self.window = window.total_seconds()
        self.requests = {}

    def allow(self, user_id):
        current_time = time.monotonic()
        if(user_id not in self.requests):
            self.requests[user_id] = deque()

        timestamps = self.requests[user_id]

        while timestamps and current_time - timestamps[0] >= self.window:
            timestamps.popleft()

        if len(timestamps) < self.max_limit:
            timestamps.append(current_time)
            return True
        return False

user_id = 'id-1'
    
rateLimiter = Ratelimiter()

for _ in range(6):
    print(rateLimiter.allow(user_id))
