
from __future__ import annotations
from app.transport.mqtt_io import subscribe_and_handle, BROKER, PORT, TOPIC
from app.security_service import unpack_and_decrypt

print(f"[SUB] broker={BROKER}:{PORT} topic='{TOPIC}'")

def _on_packet(p: bytes):
    data = unpack_and_decrypt(p)
    if isinstance(data, dict) and data.get('kind') == 'latent32_f32_v1':
        vec = data.get('vector')
        if vec is not None:
            print(f"[SUB] latent (32x f32) - first 4: {vec[:4]}")
        else:
            print(f"[SUB] latent raw bytes (numpy non dispo): {len(data['raw'])} bytes")
    else:
        print(f"[SUB] decrypted: {data}")

subscribe_and_handle(_on_packet)
