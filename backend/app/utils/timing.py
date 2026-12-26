"""Timing context manager and decorator."""
import time
from collections.abc import Generator
from contextlib import contextmanager


@contextmanager
def timer(label: str = '') -> Generator[None, None, None]:
    start = time.perf_counter()
    try:
        yield
    finally:
        elapsed = (time.perf_counter() - start) * 1000
        print(f'[{label}] {elapsed:.2f} ms')