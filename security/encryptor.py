
from dataclasses import dataclass
from Crypto.Cipher import AES
from .packet import Packet
from app.config import PROTOCOL_VERSION, ALG_AES_GCM_128
from app.state.counter_store import next_counter

def make_aad(version: int, alg: int, counter: int) -> bytes:
    return f'ver={version};alg={alg};ctr={counter}'.encode()

@dataclass
class SecureTransmitter:
    key: bytes
    boot_nonce: bytes
    def encrypt_payload(self, payload: bytes) -> Packet:
        counter = next_counter()
        nonce = self.boot_nonce + counter.to_bytes(4, 'big')
        cipher = AES.new(self.key, AES.MODE_GCM, nonce=nonce)
        aad = make_aad(PROTOCOL_VERSION, ALG_AES_GCM_128, counter)
        cipher.update(aad)
        ciphertext, tag = cipher.encrypt_and_digest(payload)
        return Packet(PROTOCOL_VERSION, ALG_AES_GCM_128, counter, nonce, ciphertext, tag)
