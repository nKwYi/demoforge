"""Simplified 64-bit pHash — stdlib-only.

Classic pHash (for images):
    1. Reduce to 32x32 grayscale.
    2. Compute the DCT.
    3. Take the top-left 8x8 low-frequency coefficients.
    4. Compare each coefficient to the median of the 64 → 64 bits.

The real implementation in this skill would run that pipeline on actual
screenshots captured by Playwright. To keep this demo stdlib-only and
deterministic (so tests can assert exact values) we collapse the pipeline
to:

    1. Hash the input with SHA-256 (256 deterministic bits).
    2. Optionally prepend a per-context salt (so "page" and "design-ref"
       fingerprints live in distinct spaces).
    3. Take the first 8 bytes → 64-bit unsigned integer.

The public interface (``phash``, ``hamming_distance``, ``similarity``)
matches what a real perceptual hash would expose, and the output is
stable across runs.
"""
from __future__ import annotations

import hashlib
from typing import Union

HASH_BITS = 64
HASH_BYTES = HASH_BITS // 8  # 8
HASH_MAX = 1 << HASH_BITS  # exclusive upper bound

__all__ = ["phash", "hamming_distance", "similarity", "fingerprint_hex"]


def phash(data: Union[str, bytes, bytearray, memoryview], *, seed_salt: str = "") -> int:
    """Return a 64-bit perceptual-style fingerprint of *data*.

    Args:
        data: Text (UTF-8 encoded) or bytes to hash.
        seed_salt: Optional per-context salt. Use different salts for
            pages vs. design refs so the same path string produces
            different fingerprints in each role.

    Returns:
        Unsigned 64-bit integer in ``[0, 2**64)``.

    Raises:
        TypeError: if *data* is not ``str`` or bytes-like.
    """
    if isinstance(data, str):
        payload = data.encode("utf-8")
    elif isinstance(data, (bytes, bytearray, memoryview)):
        payload = bytes(data)
    else:
        raise TypeError(
            f"phash expects str or bytes-like, got {type(data).__name__}"
        )

    if seed_salt:
        payload = seed_salt.encode("utf-8") + b"\x00" + payload

    digest = hashlib.sha256(payload).digest()  # 32 bytes
    return int.from_bytes(digest[:HASH_BYTES], "big", signed=False)


def hamming_distance(h1: int, h2: int) -> int:
    """Count the number of differing bits between two 64-bit fingerprints.

    Raises:
        ValueError: if either argument isn't a 64-bit unsigned integer.
    """
    if not (isinstance(h1, int) and isinstance(h2, int)):
        raise ValueError("hashes must be integers")
    if not (0 <= h1 < HASH_MAX and 0 <= h2 < HASH_MAX):
        raise ValueError(
            f"hashes must be in [0, 2**64); got {h1:#x} and {h2:#x}"
        )
    xor = h1 ^ h2
    # Brian Kernighan's bit count — O(popcount).
    count = 0
    while xor:
        xor &= xor - 1
        count += 1
    return count


def similarity(h1: int, h2: int) -> float:
    """Return perceptual similarity in ``[0.0, 1.0]`` (1.0 == identical)."""
    return 1.0 - hamming_distance(h1, h2) / HASH_BITS


def fingerprint_hex(value: int) -> str:
    """Render a 64-bit fingerprint as 16-char lower-case hex (debug helper)."""
    if not (0 <= value < HASH_MAX):
        raise ValueError(f"fingerprint out of range: {value:#x}")
    return f"{value:016x}"
