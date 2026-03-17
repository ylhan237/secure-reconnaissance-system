
import numpy as np
import pytest
from app.security_service import secure_and_pack_latent_f32x32, unpack_and_decrypt
from security.packet import Packet

def test_nominal_roundtrip_latent():
    vec = np.linspace(-1.0,1.0,32,dtype=np.float32)
    wire = secure_and_pack_latent_f32x32(vec)
    data = unpack_and_decrypt(wire)
    assert isinstance(data, dict) and data.get('kind')=='latent32_f32_v1'
    out = data['vector']
    assert out.shape==(32,) and out.dtype==np.float32

def test_tamper_ciphertext_fails():
    vec = np.random.randn(32).astype(np.float32)
    wire = secure_and_pack_latent_f32x32(vec)
    pkt = Packet.from_bytes(wire)
    bad_ct = pkt.ciphertext[:-1] + bytes([pkt.ciphertext[-1]^1])
    bad = Packet(pkt.version, pkt.alg, pkt.counter, pkt.nonce, bad_ct, pkt.tag)
    with pytest.raises(Exception):
        unpack_and_decrypt(bad.to_bytes())

def test_aad_header_change_fails():
    vec = np.random.randn(32).astype(np.float32)
    wire = secure_and_pack_latent_f32x32(vec)
    pkt = Packet.from_bytes(wire)
    bad = Packet(pkt.version, pkt.alg, pkt.counter+1, pkt.nonce, pkt.ciphertext, pkt.tag)
    with pytest.raises(Exception):
        unpack_and_decrypt(bad.to_bytes())

def test_replay_rejected():
    vec = np.random.randn(32).astype(np.float32)
    wire = secure_and_pack_latent_f32x32(vec)
    assert isinstance(unpack_and_decrypt(wire), dict)
    with pytest.raises(Exception):
        unpack_and_decrypt(wire)
