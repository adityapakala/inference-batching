"""Simulate one inference worker under different dynamic batching policies."""

import json
import math
import random
from collections import deque
from statistics import mean


def arrivals(seed=37, count=1000):
    rng = random.Random(seed)
    time = 0
    requests = []
    for i in range(count):
        time += rng.expovariate(0.48 if i % 200 < 45 else 0.17)
        requests.append((time, rng.choice((16, 32, 64, 128))))
    return requests


def simulate(requests, cap, wait_ms):
    queue = deque(requests)
    now = 0.0
    latencies, busy, padded_tokens = [], 0.0, 0
    while queue:
        first = queue[0][0]
        now = max(now, first)
        deadline = max(now, first + wait_ms)
        if len(queue) >= cap:
            deadline = min(deadline, max(now, queue[cap - 1][0]))
        now = deadline
        batch = []
        while queue and queue[0][0] <= now and len(batch) < cap:
            batch.append(queue.popleft())
        longest = max(tokens for _, tokens in batch)
        padded_tokens += longest * len(batch) - sum(tokens for _, tokens in batch)
        duration = 2 + longest * (0.018 + 0.004 * len(batch))
        busy += duration
        now += duration
        latencies.extend(now - arrival for arrival, _ in batch)
    elapsed = now - requests[0][0]
    return {
        "mean_ms": round(mean(latencies), 2),
        "p95_ms": round(sorted(latencies)[math.ceil(0.95 * len(latencies)) - 1], 2),
        "requests_over_25ms": sum(latency > 25 for latency in latencies),
        "worker_utilization": round(busy / elapsed, 3),
        "padded_tokens": padded_tokens,
    }


if __name__ == "__main__":
    requests = arrivals()
    print(json.dumps({name: simulate(requests, cap, wait) for name, cap, wait in
                      (("single", 1, 0), ("batch_4_wait_2ms", 4, 2),
                       ("batch_8_wait_6ms", 8, 6))}, indent=2))
