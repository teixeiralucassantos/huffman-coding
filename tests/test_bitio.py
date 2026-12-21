import pytest

from huffman_coding.bitio import BitReader, BitWriter


def _read_n_bits(reader, n):
    value = 0
    for _ in range(n):
        value = (value << 1) | reader.read_bit()
    return value


class TestBitWriter:
    def test_single_byte_exact(self):
        writer = BitWriter()
        writer.write_bits(0b10110010, 8)
        assert writer.getvalue() == bytes([0b10110010])

    def test_partial_byte_is_padded_with_zeros(self):
        writer = BitWriter()
        writer.write_bits(0b101, 3)
        # Padded to 10100000.
        assert writer.getvalue() == bytes([0b10100000])

    def test_multiple_writes_concatenate_bit_by_bit(self):
        writer = BitWriter()
        writer.write_bits(0b1, 1)
        writer.write_bits(0b0, 1)
        writer.write_bits(0b11, 2)
        writer.write_bits(0b0000, 4)
        assert writer.getvalue() == bytes([0b10110000])

    def test_empty_writer(self):
        assert BitWriter().getvalue() == b""

    def test_write_spanning_multiple_bytes(self):
        writer = BitWriter()
        writer.write_bits(0b1, 1)
        for _ in range(10):
            writer.write_bits(0b1, 1)
        value = writer.getvalue()
        assert len(value) == 2  # 11 bits -> 2 bytes, padded


class TestBitReader:
    def test_reads_bits_most_significant_first(self):
        reader = BitReader(bytes([0b10110010]))
        bits = [reader.read_bit() for _ in range(8)]
        assert bits == [1, 0, 1, 1, 0, 0, 1, 0]

    def test_reading_past_the_end_raises(self):
        reader = BitReader(bytes([0b11111111]))
        for _ in range(8):
            reader.read_bit()
        with pytest.raises(EOFError):
            reader.read_bit()


class TestRoundTrip:
    def test_writer_then_reader_recovers_each_value(self):
        writer = BitWriter()
        values = [(0b101, 3), (0b11001, 5), (0b0, 1), (0b1111, 4)]
        for value, length in values:
            writer.write_bits(value, length)
        data = writer.getvalue()
        reader = BitReader(data)
        for value, length in values:
            assert _read_n_bits(reader, length) == value
