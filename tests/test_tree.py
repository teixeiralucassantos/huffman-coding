import pytest

from huffman_coding.tree import code_lengths_from_frequencies


class TestCodeLengths:
    def test_empty_frequencies(self):
        assert code_lengths_from_frequencies({}) == {}

    def test_single_symbol_gets_length_one(self):
        """A degenerate one-symbol input must not get length 0 - a
        zero-length code would mean "this symbol costs no bits at
        all", making the encoded stream impossible to delimit."""
        assert code_lengths_from_frequencies({42: 100}) == {42: 1}

    def test_two_symbols_get_length_one_each(self):
        lengths = code_lengths_from_frequencies({1: 5, 2: 5})
        assert lengths == {1: 1, 2: 1}

    def test_more_frequent_symbol_gets_a_shorter_or_equal_code(self):
        lengths = code_lengths_from_frequencies({"rare": 1, "common": 1000})
        assert lengths["common"] <= lengths["rare"]

    def test_every_symbol_present_gets_a_length(self):
        frequencies = {1: 10, 2: 5, 3: 1, 4: 1}
        lengths = code_lengths_from_frequencies(frequencies)
        assert set(lengths) == set(frequencies)

    def test_kraft_inequality_holds(self):
        """A valid prefix code must satisfy Kraft's inequality: the
        sum of 2^-length over every symbol is at most 1. This is the
        fundamental correctness property of any Huffman-style code,
        independent of which specific lengths get assigned."""
        frequencies = {1: 50, 2: 25, 3: 12, 4: 8, 5: 4, 6: 1}
        lengths = code_lengths_from_frequencies(frequencies)
        total = sum(2 ** -length for length in lengths.values())
        assert total <= 1.0 + 1e-9

    def test_many_tied_frequencies_does_not_crash(self):
        """Every symbol has the identical frequency, so the heap must
        repeatedly compare entries whose first element ties - this is
        exactly the case a missing tie-breaking counter crashes on."""
        frequencies = {symbol: 1 for symbol in range(50)}
        lengths = code_lengths_from_frequencies(frequencies)
        assert set(lengths) == set(frequencies)
