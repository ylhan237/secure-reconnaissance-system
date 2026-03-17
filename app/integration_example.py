
"""
Exemple d'intégration dans ton pipeline :
- la fonction `send_ia_latent(vec)` prend un vecteur numpy (1,32) ou (32,) float32,
  chiffre et renvoie le paquet binaire (bytes) OR l'envoie via MQTT si SEND_MQTT=1.
"""
from __future__ import annotations
import os
import numpy as np
from app.security_service import secure_and_pack_latent_f32x32
from app.transport.mqtt_io import publish_packet

def send_ia_latent(vec: np.ndarray) -> bytes:
    pkt = secure_and_pack_latent_f32x32(vec, endianness='little')
    if os.getenv('SEND_MQTT','0') == '1':
        publish_packet(pkt)
    return pkt

if __name__ == '__main__':
    x = np.random.randn(32).astype(np.float32)
    wire = send_ia_latent(x)
    print('Paquet prêt (bytes) len=', len(wire))
