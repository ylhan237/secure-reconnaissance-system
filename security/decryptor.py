
from dataclasses import dataclass
from Crypto.Cipher import AES
from .packet import Packet
from .encryptor import make_aad
from app.state.replay_cache import ReplayCache

@dataclass
class SecureReceiver:
    key: bytes
    replay: ReplayCache
    def decrypt_packet(self, pkt: Packet) -> bytes:
        self.replay.assert_fresh(pkt.counter)
        cipher = AES.new(self.key, AES.MODE_GCM, nonce=pkt.nonce)
        aad = make_aad(pkt.version, pkt.alg, pkt.counter)
        cipher.update(aad)
        pt = cipher.decrypt_and_verify(pkt.ciphertext, pkt.tag)
        self.replay.commit(pkt.counter)
        return pt
