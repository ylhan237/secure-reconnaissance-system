
from __future__ import annotations
import os
from app.security_service import secure_and_pack, secure_and_pack_latent_f32x32, secure_and_pack_npy_file
from app.transport.mqtt_io import publish_packet, BROKER, PORT, TOPIC

mode = os.getenv('SRP_IA_INPUT', 'id')  # 'id' | 'signal' | 'latent' | 'npy'

if mode == 'id':
    decision = {'kind':'id','id': 12345, 'hamming': 27}
    packet = secure_and_pack(decision)
elif mode == 'signal':
    decision = {'kind':'signal','signal': {'id':1,'f_mhz':446.00625,'w_khz':12.5,'rep_ms':5.0,'mod':'analogique'}}
    packet = secure_and_pack(decision)
elif mode == 'latent':
    import numpy as np
    npy_path = os.getenv('SRP_LATENT_PATH')
    if npy_path:
        vec = np.load(npy_path)
        packet = secure_and_pack_latent_f32x32(vec, endianness='little')
    else:
        vec = np.random.randn(32).astype(np.float32)
        packet = secure_and_pack_latent_f32x32(vec, endianness='little')
elif mode == 'npy':
    path = os.getenv('SRP_LATENT_PATH')
    if not path:
        raise ValueError('SRP_LATENT_PATH requis pour mode npy')
    packet = secure_and_pack_npy_file(path)
else:
    raise ValueError("SRP_IA_INPUT must be 'id' | 'signal' | 'latent' | 'npy'")

print(f"[PUB] broker={BROKER}:{PORT} topic='{TOPIC}' bytes={len(packet)}")
publish_packet(packet)
print('[PUB] sent.')
