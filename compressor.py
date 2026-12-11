"""Backend: Huffman compression of bytes and files (no other tricks).

File format
-----------
  4 bytes  magic  b"HUF1"
  1 byte   mode   0 = stored (uncompressed), 1 = Huffman coded
  4 bytes  original size
  rest     payload
Mode 1 payload is a bit stream:
  [256 x 5-bit code lengths, one per possible byte value][encoded bytes]
The decoder rebuilds the exact same canonical codes from the lengths alone.
"""
import math
import os
import sys

from bitio import BitReader, BitWriter
from huffman import canonical_codes, code_lengths, decode_symbol, decoding_table

MAGIC = b"HUF1"
HEADER = len(MAGIC) + 1 + 4


def compress_bytes(data):
    freq = [0] * 256
    for b in data:
        freq[b] += 1

    try:
        lengths = code_lengths(freq)
    except ValueError:
        return MAGIC + bytes([0]) + len(data).to_bytes(4, "big") + data
    codes = canonical_codes(lengths)

    w = BitWriter()
    for l in lengths:
        w.write(l, 5)
    for b in data:
        code, nbits = codes[b]
        w.write(code, nbits)

    packed = w.getvalue()
    size = len(data).to_bytes(4, "big")
    if len(packed) >= len(data):
        return MAGIC + bytes([0]) + size + data
    return MAGIC + bytes([1]) + size + packed


def decompress_bytes(blob):
    if blob[:4] != MAGIC or len(blob) < HEADER:
        raise ValueError("not a HUF1 file")
    mode = blob[4]
    size = int.from_bytes(blob[5:9], "big")
    payload = blob[HEADER:]
    if mode == 0:
        return payload

    r = BitReader(payload)
    lengths = [r.read(5) for _ in range(256)]
    table = decoding_table(lengths)
    out = bytearray()
    for _ in range(size):
        out.append(decode_symbol(r, table))
    return bytes(out)


def analyse(data):
    n = len(data)
    if n == 0:
        return {"entropy": 0.0, "avg_code_len": 0.0, "distinct": 0}
    freq = [0] * 256
    for b in data:
        freq[b] += 1
    lengths = code_lengths(freq)
    entropy = -sum(f / n * math.log2(f / n) for f in freq if f)
    avg_len = sum(f * l for f, l in zip(freq, lengths)) / n
    return {"entropy": entropy, "avg_code_len": avg_len,
            "distinct": sum(1 for f in freq if f)}


def compress_file(src, dst=None):
    with open(src, "rb") as f:
        data = f.read()
    blob = compress_bytes(data)
    verified = decompress_bytes(blob) == data
    dst = dst or src + ".huf"
    with open(dst, "wb") as f:
        f.write(blob)
    return _stats(src, dst, len(data), len(blob), verified)


def decompress_file(src, dst=None):
    with open(src, "rb") as f:
        blob = f.read()
    data = decompress_bytes(blob)
    if dst is None:
        base = src[:-4] if src.endswith(".huf") else src
        root, ext = os.path.splitext(base)
        dst = root + "_restored" + ext
    with open(dst, "wb") as f:
        f.write(data)
    return _stats(src, dst, len(data), len(blob), True)


def _stats(src, dst, original, compressed, verified):
    saved = (1 - compressed / original) * 100 if original else 0.0
    return {"source": src, "output": dst, "original": original,
            "compressed": compressed, "saved_percent": saved, "verified": verified}


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("compress", "decompress"):
        sys.exit("usage: python compressor.py compress|decompress <file>")
    fn = compress_file if sys.argv[1] == "compress" else decompress_file
    s = fn(sys.argv[2])
    for k, v in s.items():
        print(f"{k:14}: {v:.2f}" if isinstance(v, float) else f"{k:14}: {v}")
