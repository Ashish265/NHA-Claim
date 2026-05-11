from __future__ import annotations

from contextlib import contextmanager
from time import perf_counter


@contextmanager
def trace_span(name: str):
    start = perf_counter()
    yield
    duration_ms = round((perf_counter() - start) * 1000, 2)
    print({"span": name, "duration_ms": duration_ms})
