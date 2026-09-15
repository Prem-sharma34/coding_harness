import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from rate_limit import SlidingWindow, generate_content, is_rate_limited


class FakeClock:
    def __init__(self):
        self.t = 0.0
        self.slept = []

    def clock(self):
        return self.t

    def sleep(self, seconds):
        self.slept.append(seconds)
        self.t += seconds


class SlidingWindowTests(unittest.TestCase):
    def test_16th_call_waits_until_oldest_leaves_the_window(self):
        clock = FakeClock()
        limiter = SlidingWindow(
            max_calls=15, window_s=60, clock=clock.clock, sleep=clock.sleep
        )
        for _ in range(15):
            limiter.wait()
        self.assertEqual(clock.slept, [])

        limiter.wait()
        self.assertEqual(clock.slept, [60])

    def test_no_wait_after_window_slides(self):
        clock = FakeClock()
        limiter = SlidingWindow(
            max_calls=15, window_s=60, clock=clock.clock, sleep=clock.sleep
        )
        for _ in range(15):
            limiter.wait()
        clock.t += 60
        limiter.wait()
        self.assertEqual(clock.slept, [])


class RateLimitedError(Exception):
    def __init__(self, code=429, retry_after=None):
        super().__init__("RESOURCE_EXHAUSTED")
        self.code = code
        self.response = type("Resp", (), {"headers": {}})()
        if retry_after is not None:
            self.response.headers["Retry-After"] = str(retry_after)


class OtherError(Exception):
    pass


class FakeModels:
    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.calls = 0

    def generate_content(self, **kwargs):
        self.calls += 1
        item = self.outcomes.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


class FakeClient:
    def __init__(self, outcomes):
        self.models = FakeModels(outcomes)


class GenerateContentTests(unittest.TestCase):
    def test_retries_on_429_then_succeeds(self):
        clock = FakeClock()
        limiter = SlidingWindow(
            max_calls=15, window_s=60, clock=clock.clock, sleep=clock.sleep
        )
        client = FakeClient([RateLimitedError(retry_after=12), "ok"])

        result = generate_content(
            client,
            limiter,
            sleep=clock.sleep,
            model="x",
            contents="hi",
        )

        self.assertEqual(result, "ok")
        self.assertEqual(client.models.calls, 2)
        self.assertIn(12, clock.slept)

    def test_other_errors_are_not_retried(self):
        clock = FakeClock()
        limiter = SlidingWindow(
            max_calls=15, window_s=60, clock=clock.clock, sleep=clock.sleep
        )
        client = FakeClient([OtherError("boom")])

        with self.assertRaises(OtherError):
            generate_content(client, limiter, sleep=clock.sleep, model="x")
        self.assertEqual(client.models.calls, 1)

    def test_is_rate_limited_detects_429(self):
        self.assertTrue(is_rate_limited(RateLimitedError()))
        self.assertFalse(is_rate_limited(OtherError("nope")))


if __name__ == "__main__":
    unittest.main()
