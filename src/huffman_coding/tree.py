"""Building a Huffman tree from symbol frequencies, and reading off
each symbol's code length (not the tree shape itself, which the
canonical-code step in ``codes.py`` throws away deliberately).
"""

from __future__ import annotations

import heapq
import itertools
from dataclasses import dataclass

__all__ = ["HuffmanError", "code_lengths_from_frequencies"]


class HuffmanError(ValueError):
    pass


@dataclass
class _Node:
    freq: int
    symbol: int | None  # None for an internal node
    left: "_Node | None" = None
    right: "_Node | None" = None


def code_lengths_from_frequencies(frequencies: dict[int, int]) -> dict[int, int]:
    """Returns each symbol's Huffman code length. A single unique
    symbol is a special case handled explicitly: a real Huffman tree
    needs at least two leaves to produce a left/right split, so a
    naive build on one symbol either crashes or (worse) assigns it
    length 0, meaning "this symbol costs zero bits" - which would make
    the encoded stream impossible to delimit. One unique symbol always
    gets length 1 here.
    """
    if not frequencies:
        return {}
    if len(frequencies) == 1:
        (only_symbol,) = frequencies
        return {only_symbol: 1}

    # heapq compares the pushed tuples element-wise, and two equal-
    # frequency entries would otherwise fall through to comparing
    # _Node objects directly, which has no defined ordering and
    # raises TypeError the moment two frequencies tie. A monotonically
    # increasing tie-breaking counter avoids that without needing to
    # make _Node orderable at all.
    counter = itertools.count()
    heap = [(freq, next(counter), _Node(freq=freq, symbol=symbol)) for symbol, freq in frequencies.items()]
    heapq.heapify(heap)

    while len(heap) > 1:
        freq_a, _, node_a = heapq.heappop(heap)
        freq_b, _, node_b = heapq.heappop(heap)
        merged = _Node(freq=freq_a + freq_b, symbol=None, left=node_a, right=node_b)
        heapq.heappush(heap, (merged.freq, next(counter), merged))

    _, _, root = heap[0]
    lengths: dict[int, int] = {}
    _walk(root, depth=0, lengths=lengths)
    return lengths


def _walk(node: _Node, depth: int, lengths: dict[int, int]) -> None:
    if node.symbol is not None:
        lengths[node.symbol] = depth
        return
    _walk(node.left, depth + 1, lengths)
    _walk(node.right, depth + 1, lengths)
