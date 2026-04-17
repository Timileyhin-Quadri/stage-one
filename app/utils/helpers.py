"""
Utility helpers: UUID v7 generation and age-group classification.
"""

import os
import time
import uuid


# ---------------------------------------------------------------------------
# UUID v7
# ---------------------------------------------------------------------------

def generate_uuid7() -> str:
    """
    Generate a UUID version 7 (time-ordered, random).

    Layout (128 bits):
      [0:48]   – Unix epoch milliseconds
      [48:52]  – version nibble (0b0111 = 7)
      [52:64]  – random (12 bits)
      [64:66]  – variant bits (0b10)
      [66:128] – random (62 bits)
    """
    timestamp_ms = int(time.time() * 1000)

    rand_a = int.from_bytes(os.urandom(2), "big") & 0x0FFF       # 12 bits
    rand_b = int.from_bytes(os.urandom(8), "big") & 0x3FFFFFFFFFFFFFFF  # 62 bits

    high = (timestamp_ms << 16) | (0x7 << 12) | rand_a
    low  = (0b10 << 62) | rand_b

    int_val = (high << 64) | low
    return str(uuid.UUID(int=int_val))


# ---------------------------------------------------------------------------
# Age-group classifier
# ---------------------------------------------------------------------------

def classify_age_group(age: int) -> str:
    """Return a human-readable age group for the given age."""
    if age <= 12:
        return "child"
    if age <= 19:
        return "teenager"
    if age <= 59:
        return "adult"
    return "senior"