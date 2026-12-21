"""Huffman coding with canonical codes and byte-exact encode/decode."""

from .codes import canonical_codes_from_lengths
from .encode import decode, encode
from .tree import HuffmanError, code_lengths_from_frequencies

__version__ = "0.1.0"

__all__ = [
    "HuffmanError",
    "canonical_codes_from_lengths",
    "code_lengths_from_frequencies",
    "decode",
    "encode",
]
