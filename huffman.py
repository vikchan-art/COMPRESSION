"""Huffman coding implementation."""
import heapq

MAX_CODE_LENGTH = 31


class Node:
    def __init__(self, freq, symbol=None, left=None, right=None):
        self.freq = freq
        self.symbol = symbol
        self.left = left
        self.right = right

    def __lt__(self, other):
        return self.freq < other.freq


def code_lengths(freqs):
    heap = [Node(f, symbol=s) for s, f in enumerate(freqs) if f > 0]
    lengths = [0] * len(freqs)
    if not heap:
        return lengths
    if len(heap) == 1:
        lengths[heap[0].symbol] = 1
        return lengths

    heapq.heapify(heap)
    while len(heap) > 1:
        a = heapq.heappop(heap)
        b = heapq.heappop(heap)
        heapq.heappush(heap, Node(a.freq + b.freq, left=a, right=b))
    root = heap[0]

    stack = [(root, 0)]
    while stack:
        node, depth = stack.pop()
        if node.symbol is not None:
            lengths[node.symbol] = depth
        else:
            stack.append((node.left, depth + 1))
            stack.append((node.right, depth + 1))

    if max(lengths) > MAX_CODE_LENGTH:
        raise ValueError("code too long for header format")
    return lengths


def canonical_codes(lengths):
    codes = {}
    code = 0
    prev_len = 0
    for length, sym in sorted((l, s) for s, l in enumerate(lengths) if l > 0):
        code <<= (length - prev_len)
        codes[sym] = (code, length)
        code += 1
        prev_len = length
    return codes


def decoding_table(lengths):
    return {(l, c): s for s, (c, l) in canonical_codes(lengths).items()}


def decode_symbol(reader, table):
    code = 0
    length = 0
    while length < MAX_CODE_LENGTH:
        code = (code << 1) | reader.read(1)
        length += 1
        sym = table.get((length, code))
        if sym is not None:
            return sym
    raise ValueError("corrupt data: invalid Huffman code")
