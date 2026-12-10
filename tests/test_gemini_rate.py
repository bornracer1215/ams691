"""The Gemini client's request spacing, without the network."""

import threading
import time

from dop.clients.gemini import RateLimiter


def test_calls_are_spaced_across_threads():
    limiter = RateLimiter(rpm=600)  # one call per 0.1 s
    starts: list[float] = []
    lock = threading.Lock()

    def call():
        limiter.wait()
        with lock:
            starts.append(time.monotonic())

    threads = [threading.Thread(target=call) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    starts.sort()
    gaps = [b - a for a, b in zip(starts, starts[1:], strict=False)]
    assert all(g >= 0.09 for g in gaps), gaps


def test_first_call_does_not_wait():
    t0 = time.monotonic()
    RateLimiter(rpm=1).wait()
    assert time.monotonic() - t0 < 0.05
