# huffman-coding

Huffman coding built from scratch: tree construction from byte
frequencies, canonical code assignment, bit-level packing, and a
byte-exact `encode`/`decode` round trip - no `heapq`-adjacent library
tricks skipped, no serialized tree in the output format.

## Decisions worth knowing

- **The encoded format stores a code *length* per symbol, not a
  serialized tree.** Canonical Huffman coding (the same trick DEFLATE
  and JPEG use) means any decoder that knows each symbol's code length
  can derive the exact same bit patterns the encoder used, from the
  lengths alone - sorted by `(length, symbol)`, with the first code of
  a new length computed from the previous length's count. This makes
  the header far smaller than storing the tree's actual shape.
- **A single-unique-symbol input is a stated special case**, assigned
  length 1 explicitly. A literal Huffman-tree build needs two leaves to
  produce a split; with only one symbol, there's no split to produce,
  and naively calling it "length 0" would mean "this symbol costs zero
  bits" - making the encoded bitstream impossible to delimit from
  nothing at all.
- **The heap uses a monotonically increasing tie-breaking counter**,
  not direct comparison of tree nodes. Two equal-frequency entries are
  common (a file with several equally rare byte values), and without
  the counter, `heapq` would fall through to comparing the node objects
  themselves the moment the frequencies tie - which has no defined
  ordering and raises `TypeError`.
- **When the canonical-code length jumps by more than one** (no symbol
  exists at some intermediate length), the running code shifts left by
  exactly that many bits, not by a hardcoded 1 - getting this wrong
  would make two codes share a bit prefix, breaking the no-code-is-a-
  prefix-of-another property that makes decoding unambiguous at all.
- **A uniform byte distribution may legitimately make the output
  larger than the input**, and that's correct, not a bug: Huffman
  coding only shrinks data that has exploitable redundancy, and the
  header overhead (one length byte per distinct symbol, plus
  per-symbol padding) has to go somewhere when there's no redundancy to
  pay for it.

## Usage

```python
from huffman_coding import encode, decode

data = open("file.bin", "rb").read()
compressed = encode(data)
assert decode(compressed) == data
```

## Tests

`pytest` (36 tests) plus an end-to-end demo: a skewed English-text
sample compressing to about 53% of its original size, a sparse
binary-like payload compressing to about 23%, high-entropy random data
that correctly round-trips without meaningfully shrinking (as expected
- a result the demo explicitly checks for, rather than assuming
compression always helps), and a truncated-data error path.

- `test_many_tied_frequencies_does_not_crash` and
  `test_every_byte_value_present_once` are the direct regression
  coverage for the heap tie-breaking decision: every one of 50 or 256
  symbols sharing the identical frequency is exactly the scenario a
  missing counter crashes on.
- `test_length_skip_shifts_by_more_than_one_bit` is the direct
  regression coverage for the canonical-code shift-amount decision,
  checked by verifying the resulting codes are genuinely prefix-free
  rather than just "didn't crash."
- `test_kraft_inequality_holds` cross-checks the fundamental
  correctness property of any valid prefix code (the sum of `2^-length`
  over every symbol must not exceed 1), independent of which specific
  lengths the algorithm happens to assign.

## Known limitations

- Static, single-pass coding only: the whole input's frequency table is
  built first, then used for the entire encode - no adaptive/dynamic
  Huffman coding that updates as it goes.
- The symbol table header stores one byte per distinct symbol plus one
  byte for its length, uncompressed - for small inputs with many
  distinct byte values, this header can dominate the output size (see
  the uniform-distribution test above).
- Works on raw bytes (0-255) only; encoding a `str` requires encoding
  it to bytes (e.g. UTF-8) first, same as any other byte-oriented
  format.
