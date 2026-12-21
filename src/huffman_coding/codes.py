"""Canonical Huffman codes: given only each symbol's code *length*
(not the tree shape that produced it), assign the actual bit patterns
deterministically. This is what lets the encoded format store just a
length per symbol instead of a whole serialized tree, the same trick
DEFLATE and JPEG use.
"""

from __future__ import annotations

from .tree import HuffmanError

__all__ = ["canonical_codes_from_lengths"]


def canonical_codes_from_lengths(lengths: dict[int, int]) -> dict[int, tuple[int, int]]:
    """Returns ``{symbol: (code, length)}``, where ``code`` is the
    bit pattern as an integer (its length is ``length`` bits, so
    leading zero bits matter and must be padded back in when writing
    it out - ``code`` alone does not say how many bits it needs).

    The algorithm: sort symbols by ``(length, symbol)`` - symbol value
    breaks a tie between two symbols of equal length, which is what
    makes the result reproducible regardless of the order the Huffman
    tree happened to attach them in. Walking that order, the first
    code of each new (longer) length is ``(previous length's first
    code + how many symbols had it) << (how many bits longer)``.
    """
    if not lengths:
        return {}
    if any(length <= 0 for length in lengths.values()):
        raise HuffmanError(f"every code length must be positive, got {lengths}")

    ordered = sorted(lengths, key=lambda symbol: (lengths[symbol], symbol))
    codes: dict[int, tuple[int, int]] = {}

    code = 0
    previous_length = lengths[ordered[0]]
    for symbol in ordered:
        length = lengths[symbol]
        if length > previous_length:
            # Shift the running code left by exactly as many bits as
            # the length grew - not by a fixed 1, which would be wrong
            # whenever the Huffman tree skips a length entirely (no
            # symbol has length `previous_length + 1`, only `+2`).
            code <<= (length - previous_length)
            previous_length = length
        codes[symbol] = (code, length)
        code += 1
    return codes
