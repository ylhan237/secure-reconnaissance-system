
from __future__ import annotations
import os, sys
import numpy as np
from app.security_service import secure_and_pack_latent_f32x32
from app.transport.mqtt_io import publish_packet

if len(sys.argv) < 2:
    print('Usage: python -m app.send_npy <path_to_.npy> [--send]')
    sys.exit(1)
path = sys.argv[1]
send = ('--send' in sys.argv)
vec = np.load(path)
pkt = secure_and_pack_latent_f32x32(vec, endianness='little')
print('Paquet prêt, bytes=', len(pkt))
if send:
    publish_packet(pkt)
    print('Publié sur MQTT')
