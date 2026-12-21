"""Packing/unpacking individual bits into bytes, most-significant-bit
first.
"""

from __future__ import annotations

__all__ = ["BitReader", "BitWriter"]


class BitWriter:
    def __init__(self) -> None:
        self._bytes = bytearray()
        self._current = 0
        self._bit_count = 0

    def write_bits(self, value: int, length: int) -> None:
        # Walk from the most significant bit of `value` down - writing
        # bit 0 first would reverse the bit order within each code
        # relative to how canonical_codes_from_lengths defines it.
        for i in range(length - 1, -1, -1):
            bit = (value >> i) & 1
            self._current = (self._current << 1) | bit
            self._bit_count += 1
            if self._bit_count == 8:
                self._bytes.append(self._current)
                self._current = 0
                self._bit_count = 0

    def getvalue(self) -> bytes:
        """The packed bytes. If the last byte is only partially filled,
        the remaining low bits are padded with zero - the caller must
        track the true bit count separately (e.g. via a known symbol
        count) to know where real data ends, since a padding zero bit
        is indistinguishable from a real zero bit on its own.
        """
        if self._bit_count == 0:
            return bytes(self._bytes)
        padded = self._current << (8 - self._bit_count)
        return bytes(self._bytes) + bytes([padded])


class BitReader:
    def __init__(self, data: bytes) -> None:
        self._data = data
        self._byte_index = 0
        self._bit_index = 0  # next bit to read within the current byte, MSB-first

    def read_bit(self) -> int:
        if self._byte_index >= len(self._data):
            raise EOFError("ran out of bits to read")
        byte = self._data[self._byte_index]
        bit = (byte >> (7 - self._bit_index)) & 1
        self._bit_index += 1
        if self._bit_index == 8:
            self._bit_index = 0
            self._byte_index += 1
        return bit
