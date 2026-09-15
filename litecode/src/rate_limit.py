import time
from collections import deque

MAX_CALLS = 15
WINDOW_S = 60


class SlidingWindow:
    def __init__(self, max_calls=MAX_CALLS, window_s=WINDOW_S, clock=time.monotonic, sleep=time.sleep):
        self.max_calls = max_calls
        self.window_s = window_s
        self.clock = clock
        self.sleep = sleep
        self._times = deque()

    def wait(self):
        while True:
            now = self.clock()
            while self._times and now - self._times[0] >= self.window_s:
                self._times.popleft()
            if len(self._times) < self.max_calls:
                self._times.append(now)
                return
            delay = self.window_s - (now - self._times[0])
            print(f"rate limit: waiting {delay:.1f}s")
            self.sleep(delay)


def is_rate_limited(exc):
    for attr in ("code", "status_code", "status"):
        value = getattr(exc, attr, None)
        if value == 429 or value == "RESOURCE_EXHAUSTED":
            return True
    text = str(exc).upper()
    return "429" in text or "RESOURCE_EXHAUSTED" in text


def retry_after_seconds(exc):
    response = getattr(exc, "response", None)
    headers = getattr(response, "headers", None) or {}
    raw = headers.get("Retry-After") or headers.get("retry-after")
    if raw is None:
        return None
    try:
        return max(0.0, float(raw))
    except (TypeError, ValueError):
        return None


def generate_content(client, limiter, sleep=time.sleep, max_retries=3, **kwargs):
    delays = (10, 20, 30)
    last_error = None
    for attempt in range(max_retries + 1):
        limiter.wait()
        try:
            return client.models.generate_content(**kwargs)
        except Exception as exc:
            last_error = exc
            if not is_rate_limited(exc) or attempt == max_retries:
                raise
            wait_s = retry_after_seconds(exc)
            if wait_s is None:
                wait_s = delays[min(attempt, len(delays) - 1)]
            print(f"429: retrying in {wait_s:.0f}s")
            sleep(wait_s)
    raise last_error
