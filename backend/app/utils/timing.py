"""Timing context manager and decorator."""
import time
from contextlib import contextmanager
from typing import Generator

@contextmanager
def timer(label: str = '') -> Generator[None, None, None]:
    start = time.perf_counter()
    try:
        yield
    finally:
        elapsed = (time.perf_counter() - start) * 1000
        print(f'[{label}] {elapsed:.2f} ms')