import pytest

from huffman_coding.codes import canonical_codes_from_lengths
from huffman_coding.tree import HuffmanError


class TestCanonicalCodes:
    def test_empty(self):
        assert canonical_codes_from_lengths({}) == {}

    def test_single_symbol(self):
        assert canonical_codes_from_lengths({1: 1}) == {1: (0, 1)}

    def test_equal_lengths_assigned_in_symbol_order(self):
        codes = canonical_codes_from_lengths({"b": 2, "a": 2})
        # Symbol order breaks the tie, not insertion order - "a" < "b".
        assert codes["a"][0] < codes["b"][0]

    def test_codes_are_prefix_free(self):
        """No code may be a bit-prefix of another, or decoding would
        be ambiguous - checked directly as a string-prefix test on the
        zero-padded bit representation of each code."""
        lengths = {1: 2, 2: 2, 3: 3, 4: 3}
        codes = canonical_codes_from_lengths(lengths)
        bitstrings = [format(code, f"0{length}b") for code, length in codes.values()]
        for i, a in enumerate(bitstrings):
            for j, b in enumerate(bitstrings):
                if i != j:
                    assert not b.startswith(a)

    def test_known_example_matches_the_textbook_result(self):
        # A classic canonical-Huffman worked example: lengths 2,2,2,3,3,
        # with symbols A..E by increasing length-then-symbol order give
        # codes 00, 01, 10, 110, 111.
        lengths = {"A": 2, "B": 2, "C": 2, "D": 3, "E": 3}
        codes = canonical_codes_from_lengths(lengths)
        assert codes["A"] == (0b00, 2)
        assert codes["B"] == (0b01, 2)
        assert codes["C"] == (0b10, 2)
        assert codes["D"] == (0b110, 3)
        assert codes["E"] == (0b111, 3)

    def test_length_skip_shifts_by_more_than_one_bit(self):
        """If no symbol has an intermediate length (lengths jump from
        2 straight to 4, skipping 3 entirely), the running code must
        shift left by 2 bits, not by a hardcoded 1 - a hardcoded shift
        would produce overlapping, non-prefix-free codes."""
        lengths = {"a": 2, "b": 4, "c": 4}
        codes = canonical_codes_from_lengths(lengths)
        a_code, a_len = codes["a"]
        b_code, b_len = codes["b"]
        # "a" occupies code 0 at length 2; "b" must not start with the
        # same 2-bit prefix as "a", or decoding "a" vs "b" would be
        # ambiguous on their shared leading bits.
        a_prefix = format(a_code, f"0{a_len}b")
        b_prefix = format(b_code, f"0{b_len}b")[:a_len]
        assert a_prefix != b_prefix

    def test_zero_length_is_refused(self):
        with pytest.raises(HuffmanError, match="positive"):
            canonical_codes_from_lengths({1: 0})

    def test_negative_length_is_refused(self):
        with pytest.raises(HuffmanError, match="positive"):
            canonical_codes_from_lengths({1: -1})
