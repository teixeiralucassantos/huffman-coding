"""Top-level encode/decode: builds canonical codes from the input's own
byte frequencies, writes a compact header (one length per symbol that
appears, not a serialized tree), then the bit-packed payload.
"""

from __future__ import annotations

import struct

from .bitio import BitReader, BitWriter
from .codes import canonical_codes_from_lengths
from .tree import HuffmanError, code_lengths_from_frequencies

__all__ = ["decode", "encode"]

_HEADER = struct.Struct(">IH")  # original byte count, number of distinct symbols


def encode(data: bytes) -> bytes:
    if not data:
        return _HEADER.pack(0, 0)

    frequencies: dict[int, int] = {}
    for byte in data:
        frequencies[byte] = frequencies.get(byte, 0) + 1

    lengths = code_lengths_from_frequencies(frequencies)
    codes = canonical_codes_from_lengths(lengths)

    header = _HEADER.pack(len(data), len(lengths))
    # One (symbol, length) pair per distinct byte value, sorted by
    # symbol so the header itself is deterministic - the decoder
    # rebuilds the exact same canonical codes from these lengths
    # alone, needing no other information about the tree shape.
    table = bytearray()
    for symbol in sorted(lengths):
        table.append(symbol)
        table.append(lengths[symbol])

    writer = BitWriter()
    for byte in data:
        code, length = codes[byte]
        writer.write_bits(code, length)
    payload = writer.getvalue()

    return header + bytes(table) + payload


def decode(encoded: bytes) -> bytes:
    if len(encoded) < _HEADER.size:
        raise HuffmanError("encoded data is too short to contain a header")
    original_length, symbol_count = _HEADER.unpack_from(encoded)
    if original_length == 0:
        return b""

    offset = _HEADER.size
    lengths: dict[int, int] = {}
    for _ in range(symbol_count):
        if offset + 2 > len(encoded):
            raise HuffmanError("encoded data is truncated inside the symbol table")
        symbol, length = encoded[offset], encoded[offset + 1]
        lengths[symbol] = length
        offset += 2

    codes = canonical_codes_from_lengths(lengths)
    decode_table = {(length, code): symbol for symbol, (code, length) in codes.items()}
    max_length = max(lengths.values())

    reader = BitReader(encoded[offset:])
    output = bytearray()
    for _ in range(original_length):
        code = 0
        length = 0
        while True:
            if length > max_length:
                raise HuffmanError("no matching code found; data is corrupt")
            code = (code << 1) | reader.read_bit()
            length += 1
            if (length, code) in decode_table:
                output.append(decode_table[(length, code)])
                break
    return bytes(output)
