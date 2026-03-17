
from __future__ import annotations
import numpy as np
from app.security_service import secure_and_pack, unpack_and_decrypt, secure_and_pack_latent_f32x32

def main():
    decA = {'kind':'id','id': 60816,'hamming': 43}
    pktA = secure_and_pack(decA)
    clearA = unpack_and_decrypt(pktA)
    print(f"[A] RX clear: {clearA}")

    vec = np.random.randn(32).astype(np.float32)
    pktL = secure_and_pack_latent_f32x32(vec, endianness='little')
    clearL = unpack_and_decrypt(pktL)
    if isinstance(clearL, dict) and clearL.get('kind')=='latent32_f32_v1':
        print(f"[LATENT] first 4: {clearL['vector'][:4]}")

if __name__ == '__main__':
    main()
