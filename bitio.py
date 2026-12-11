"""Bit-level input/output.

Files are made of whole bytes, but Huffman codes are made of single bits
(e.g. 'e' might be 3 bits, 'z' might be 11 bits).  These two small classes let
us write/read an arbitrary number of bits at a time.
"""


class BitWriter:
    def __init__(self):
        self.buf = bytearray()   # completed bytes
        self.cur = 0             # bits waiting to become a full byte
        self.n = 0               # how many bits are waiting in `cur`

    def write(self, value, nbits):
        """Append the lowest `nbits` bits of `value`, most significant bit first."""
        if nbits == 0:
            return
        self.cur = (self.cur << nbits) | value
        self.n += nbits
        while self.n >= 8:                       # a full byte is ready
            self.n -= 8
            self.buf.append((self.cur >> self.n) & 0xFF)
        self.cur &= (1 << self.n) - 1            # keep only the leftover bits

    def getvalue(self):
        """Return all bytes written so far, zero-padding the last partial byte."""
        out = bytes(self.buf)
        if self.n:
            out += bytes([(self.cur << (8 - self.n)) & 0xFF])
        return out


class BitReader:
    def __init__(self, data):
        self.data = data
        self.pos = 0     # next byte to load
        self.cur = 0     # loaded bits not yet consumed
        self.n = 0       # how many bits are in `cur`

    def read(self, nbits):
        """Read `nbits` bits and return them as an integer."""
        if nbits == 0:
            return 0
        while self.n < nbits:                    # load more bytes if needed
            byte = self.data[self.pos] if self.pos < len(self.data) else 0
            self.cur = (self.cur << 8) | byte
            self.pos += 1
            self.n += 8
        self.n -= nbits
        value = (self.cur >> self.n) & ((1 << nbits) - 1)
        self.cur &= (1 << self.n) - 1
        return value
