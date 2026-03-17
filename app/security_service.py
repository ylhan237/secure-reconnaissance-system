
from __future__ import annotations
import json, time
from typing import Any, Dict, Union, Iterable
from security import SecureTransmitter, SecureReceiver, Packet, get_secure_key
from app.state.boot_nonce import get_boot_nonce
from app.state.replay_cache import ReplayCache

try:
    import numpy as np
except Exception:
    np = None

MAGIC_LT32 = b"LT32"
LATENT_V1  = 0x01
END_LE     = 0x01
END_BE     = 0x02
COUNT_32   = 32

def _tx() -> SecureTransmitter:
    return SecureTransmitter(key=get_secure_key(), boot_nonce=get_boot_nonce())

def _rx() -> SecureReceiver:
    return SecureReceiver(key=get_secure_key(), replay=ReplayCache())

# JSON path (kept for backward compat)
def _validate_decision(decision: Dict[str, Any]) -> Dict[str, Any]:
    if not isinstance(decision, dict) or 'kind' not in decision:
        raise ValueError("Decision IA invalide: dict avec 'kind'")
    kind = decision['kind']
    if kind == 'id':
        if 'id' not in decision or 'hamming' not in decision:
            raise ValueError("'id' et 'hamming' requis")
        _id = decision['id']; h = decision['hamming']
        if not isinstance(h, int) or h < 0:
            raise ValueError('hamming doit être entier >=0')
        if isinstance(_id, str):
            try: _id = int(_id)
            except Exception: pass
        return {'kind':'id','id':_id,'hamming':h}
    elif kind == 'signal':
        sig = decision.get('signal', {})
        for f in ('id','f_mhz','w_khz','rep_ms','mod'):
            if f not in sig:
                raise ValueError(f"champ manquant '{f}'")
        return {'kind':'signal','signal':{
            'id': int(sig['id']),
            'f_mhz': float(sig['f_mhz']),
            'w_khz': float(sig['w_khz']),
            'rep_ms': float(sig['rep_ms']),
            'mod': str(sig['mod']).strip().lower()
        }}
    else:
        raise ValueError("kind inconnu: 'id' ou 'signal'")

def _make_payload(decision: Dict[str, Any]) -> bytes:
    if 'ts' not in decision:
        decision = {**decision, 'ts': int(time.time())}
    return json.dumps(decision, separators=(',',':')).encode('utf-8')

def secure_and_pack(decision_from_ia: Dict[str, Any]) -> bytes:
    payload = _make_payload(_validate_decision(decision_from_ia))
    pkt = _tx().encrypt_payload(payload)
    return pkt.to_bytes()

def secure_and_pack_bytes(payload_bytes: bytes) -> bytes:
    pkt = _tx().encrypt_payload(payload_bytes)
    return pkt.to_bytes()

def secure_and_pack_latent_f32x32(vector: Union[bytes, 'np.ndarray', Iterable[float]], endianness: str = 'little') -> bytes:
    if isinstance(vector, bytes):
        raw = vector
        if len(raw) != 4 * COUNT_32:
            raise ValueError('Bytes length must be exactly 128 for 32*float32')
    else:
        if np is None:
            raise RuntimeError('numpy is required for array/iterable inputs')
        arr = np.asarray(vector, dtype=np.float32)
        if arr.shape == (1, COUNT_32):
            arr = arr.reshape((COUNT_32,))
        if arr.shape != (COUNT_32,):
            raise ValueError('shape attendu (1,32) ou (32,)')
        dt = '<f4' if endianness == 'little' else '>f4'
        raw = arr.astype(dt).tobytes(order='C')
    end_code = END_LE if endianness == 'little' else END_BE
    header = MAGIC_LT32 + bytes([LATENT_V1, end_code]) + COUNT_32.to_bytes(2, 'big')
    payload = header + raw
    return secure_and_pack_bytes(payload)

def secure_and_pack_npy_file(path: str) -> bytes:
    with open(path, 'rb') as f:
        raw = f.read()
    return secure_and_pack_bytes(raw)

def unpack_and_decrypt(packet_bytes: bytes) -> Any:
    pkt = Packet.from_bytes(packet_bytes)
    pt = _rx().decrypt_packet(pkt)
    if pt.startswith(MAGIC_LT32) and len(pt) >= 8 + 4*COUNT_32:
        version  = pt[4]; end_code = pt[5]; count = int.from_bytes(pt[6:8], 'big')
        if version != LATENT_V1 or count != COUNT_32:
            raise ValueError('Latent header invalid')
        raw = pt[8:8 + 4*COUNT_32]
        if np is None:
            return {'kind':'latent32_f32_v1','endianness':'little' if end_code==1 else 'big','raw': raw}
        dt = '<f4' if end_code == END_LE else '>f4'
        arr = np.frombuffer(raw, dtype=dt, count=COUNT_32).astype(np.float32)
        return {'kind':'latent32_f32_v1','vector': arr}
    try:
        return json.loads(pt.decode('utf-8'))
    except Exception:
        return {'kind':'opaque','bytes': pt}
