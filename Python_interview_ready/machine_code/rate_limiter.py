import time
from collections import deque,defaultdict
from datetime import timedelta

# Fixed window
class RateLimiter:
    def __init__(self, max_requests, window_seconds):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = defaultdict(list)

    def allow_request(self, user_id):
        current_time = time.time()

        # Remove expired requests
        self.requests[user_id] = [
            t for t in self.requests[user_id]
            if current_time - t < self.window_seconds
        ]

        # Check request limit
        if len(self.requests[user_id]) >= self.max_requests:
            return False

        # Record current request
        self.requests[user_id].append(current_time)
        return True


# Example usage
limiter = RateLimiter(max_requests=5, window_seconds=60)

user = "user_123"

for i in range(7):
    if limiter.allow_request(user):
        print(f"Request {i+1}: Allowed")
    else:
        print(f"Request {i+1}: Blocked")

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
