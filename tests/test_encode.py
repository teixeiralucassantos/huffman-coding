import random

import pytest

from huffman_coding.encode import decode, encode
from huffman_coding.tree import HuffmanError


class TestRoundTrip:
    def test_empty_bytes(self):
        assert decode(encode(b"")) == b""

    def test_single_byte(self):
        assert decode(encode(b"a")) == b"a"

    def test_single_repeated_byte(self):
        data = b"a" * 1000
        assert decode(encode(data)) == data

    def test_two_distinct_symbols(self):
        data = b"ab" * 500
        assert decode(encode(data)) == data

    def test_realistic_text(self):
        data = b"the quick brown fox jumps over the lazy dog " * 50
        assert decode(encode(data)) == data

    def test_every_byte_value_present_once(self):
        """All 256 possible byte values, each with equal frequency -
        the worst case for heap tie-breaking during tree construction."""
        data = bytes(range(256))
        assert decode(encode(data)) == data

    def test_random_bytes(self):
        rng = random.Random(42)
        data = bytes(rng.randint(0, 255) for _ in range(5000))
        assert decode(encode(data)) == data

    def test_bytes_with_null_and_high_values(self):
        data = bytes([0, 0, 255, 255, 128, 0, 1, 254])
        assert decode(encode(data)) == data

    def test_many_random_inputs_fuzz(self):
        rng = random.Random(7)
        for _ in range(100):
            length = rng.randint(0, 200)
            alphabet_size = rng.randint(1, 20)
            data = bytes(rng.randint(0, alphabet_size - 1) for _ in range(length))
            assert decode(encode(data)) == data


class TestCompression:
    def test_skewed_distribution_compresses(self):
        """A highly skewed byte distribution should compress well
        below the original size - this is the whole point of Huffman
        coding, so a regression that silently stops compressing (while
        still round-tripping correctly) would otherwise go unnoticed."""
        data = b"a" * 900 + b"b" * 90 + b"c" * 9 + b"d" * 1
        encoded = encode(data)
        assert len(encoded) < len(data) // 2

    def test_uniform_distribution_may_expand_but_still_round_trips(self):
        """A uniform distribution over many symbols has no redundancy
        for Huffman to exploit, and the header overhead can make the
        output larger than the input - this is correct, expected
        behavior, not a bug, as long as decode() still recovers it."""
        data = bytes(range(256))
        encoded = encode(data)
        assert decode(encoded) == data


class TestErrors:
    def test_truncated_header_is_refused(self):
        with pytest.raises(HuffmanError):
            decode(b"\x00\x00")

    def test_truncated_symbol_table_is_refused(self):
        encoded = encode(b"hello world")
        with pytest.raises(HuffmanError):
            decode(encoded[:7])  # header is complete, table is cut short
