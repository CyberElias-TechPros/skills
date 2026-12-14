"""Measure the planner under concurrent load, with nothing installed.

A load test you can run from the machine that serves the app, using only the standard library. It
reports what a user feels — status codes and latency percentiles — not a synthetic score.

    python3 tools/loadtest.py --url http://127.0.0.1:8000 --path /api/health
    python3 tools/loadtest.py --url https://planner.example --path / --requests 500 --concurrency 25
    python3 tools/loadtest.py --url http://127.0.0.1:8000 --path /api/health --budget-ms 250

Exit code is 1 when any request fails to connect, any response is 5xx, or p95 exceeds the budget.
Run it against a staging copy: it is deliberately not part of CI, where a shared runner measures the
runner rather than the app.
"""
from __future__ import annotations

import argparse
import json
import queue
import sys
import threading
import time
import urllib.error
import urllib.request


def one(base: str, path: str, timeout: float) -> tuple[int, float]:
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(base.rstrip("/") + path, timeout=timeout) as response:
            response.read()
            return response.status, (time.perf_counter() - start) * 1000
    except urllib.error.HTTPError as error:
        error.read()
        return error.code, (time.perf_counter() - start) * 1000
    except (urllib.error.URLError, TimeoutError, ConnectionError):
        return 0, (time.perf_counter() - start) * 1000


def percentile(values: list[float], share: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, int(round(share * (len(ordered) - 1)))))
    return round(ordered[index], 1)


def run(base: str, path: str = "/", requests: int = 200, concurrency: int = 10,
        timeout: float = 10.0) -> dict:
    """Issue `requests` GETs with `concurrency` workers; return statuses and latency percentiles."""
    work: queue.Queue[int] = queue.Queue()
    for index in range(requests):
        work.put(index)
    results: list[tuple[int, float]] = []
    lock = threading.Lock()

    def worker() -> None:
        while True:
            try:
                work.get_nowait()
            except queue.Empty:
                return
            status, ms = one(base, path, timeout)
            with lock:
                results.append((status, ms))
            work.task_done()

    started = time.perf_counter()
    threads = [threading.Thread(target=worker, daemon=True) for _ in range(max(1, concurrency))]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    elapsed = time.perf_counter() - started

    latencies = [ms for _, ms in results]
    statuses: dict[int, int] = {}
    for status, _ in results:
        statuses[status] = statuses.get(status, 0) + 1
    failures = sum(count for status, count in statuses.items() if status == 0 or status >= 500)
    return {
        "url": base.rstrip("/") + path,
        "path": path,
        "requests": len(results),
        "concurrency": concurrency,
        "seconds": round(elapsed, 2),
        "requests_per_second": round(len(results) / elapsed, 1) if elapsed else 0.0,
        "statuses": dict(sorted(statuses.items())),
        "errors": failures,
        "mean_ms": round(sum(latencies) / len(latencies), 1) if latencies else 0.0,
        "p50_ms": percentile(latencies, 0.50),
        "p95_ms": percentile(latencies, 0.95),
        "max_ms": round(max(latencies), 1) if latencies else 0.0,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="A standard-library load test for the planner.")
    parser.add_argument("--url", required=True, help="base URL, e.g. http://127.0.0.1:8000")
    parser.add_argument("--path", default="/", help="path to request (default /)")
    parser.add_argument("--requests", type=int, default=200)
    parser.add_argument("--concurrency", type=int, default=10)
    parser.add_argument("--timeout", type=float, default=10.0)
    parser.add_argument("--budget-ms", type=float, default=0.0,
                        help="fail when p95 exceeds this many milliseconds")
    parser.add_argument("--json", action="store_true", help="print the report as JSON only")
    args = parser.parse_args(argv)

    report = run(args.url, args.path, args.requests, args.concurrency, args.timeout)
    if args.json:
        print(json.dumps(report, indent=1))
    else:
        print(f"{report['requests']} requests · {report['concurrency']} at a time · "
              f"{report['requests_per_second']}/s · {report['seconds']}s")
        print(f"  statuses   {report['statuses']}")
        print(f"  latency    mean {report['mean_ms']} ms · p50 {report['p50_ms']} ms · "
              f"p95 {report['p95_ms']} ms · max {report['max_ms']} ms")
    if report["errors"]:
        print(f"  {report['errors']} failed request(s) (connect error or 5xx)", file=sys.stderr)
        return 1
    if args.budget_ms and report["p95_ms"] > args.budget_ms:
        print(f"  p95 {report['p95_ms']} ms exceeds the {args.budget_ms} ms budget", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
