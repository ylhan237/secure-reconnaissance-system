
from dataclasses import dataclass
import struct
_HEADER_FMT = '!BBI12sH'
_HEADER_SIZE = struct.calcsize(_HEADER_FMT)
@dataclass
class Packet:
    version: int
    alg: int
    counter: int
    nonce: bytes
    ciphertext: bytes
    tag: bytes
    def to_bytes(self) -> bytes:
        hdr = struct.pack(_HEADER_FMT, self.version, self.alg, self.counter, self.nonce, len(self.ciphertext))
        return hdr + self.ciphertext + self.tag
    @classmethod
    def from_bytes(cls, data: bytes) -> 'Packet':
        if len(data) < _HEADER_SIZE + 16:
            raise ValueError('packet too short')
        ver, alg, counter, nonce, clen = struct.unpack(_HEADER_FMT, data[:_HEADER_SIZE])
        start = _HEADER_SIZE; end = start + clen
        ct = data[start:end]; tag = data[end:end+16]
        return cls(ver, alg, counter, nonce, ct, tag)
