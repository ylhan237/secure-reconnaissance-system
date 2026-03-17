# secure-reconnaissance-system
# Secure Radio Project — Latent (32×float32) + JSON + MQTT + TLS + Tests

## Installation
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -U pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## A) Publier un latent depuis un `.npy`
```powershell
$env:SRP_IA_INPUT='latent'
$env:SRP_LATENT_PATH='D:\Inge 5\Projet\vecteur_latent_pur.npy'
.\.venv\Scripts\python.exe -m app.demo_mqtt_pub
```

## B) Tests PyTest (falsification / AAD / rejeu)
```powershell
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe -m pytest -q
```
Les tests :
- `test_tamper_ciphertext_fails` : 1 bit modifié ⇒ **échec GCM**
- `test_aad_header_change_fails` : header altéré ⇒ **échec** (AAD)
- `test_replay_rejected` : même paquet 2× ⇒ **rejet**

## C) Activer TLS (transport chiffré)
1) Démarre un Mosquitto avec TLS (exemple de conf dans `certs/mosquitto_tls_example.conf`).
2) Côté client, exporte :
```powershell
$env:MQTT_TLS='1'
$env:MQTT_CA_FILE='C:\path\to\ca.crt'
# (optionnel mTLS)
$env:MQTT_CLIENT_CERT='C:\path\to\client.crt'
$env:MQTT_CLIENT_KEY='C:\path\to\client.key'
$env:MQTT_BROKER_HOST='localhost'
$env:MQTT_PORT='8883'
.\.venv\Scripts\python.exe -m app.demo_mqtt_sub
```
Puis publie normalement (les messages restent **déjà chiffrés** par AES‑GCM en plus du TLS).

## D) Intégration dans ton pipeline
```python
# dans ton code de pipeline
import numpy as np
from app.security_service import secure_and_pack_latent_f32x32
from app.transport.mqtt_io import publish_packet

vec = np.load('D:/Inge 5/Projet/vecteur_latent_pur.npy')  # (1,32) ou (32,) float32
pkt = secure_and_pack_latent_f32x32(vec)  # bytes chiffrés prêts à l'envoi
publish_packet(pkt)  # MQTT (QoS 1)
```
Alternative : `python -m app.send_npy D:\...\vecteur_latent_pur.npy --send`.

## Notes sécu
- AES‑128‑GCM (payload chiffré + authentifié), AAD(header ver|alg|counter), nonce = boot_nonce(8)||counter(4), anti‑rejeu.
- Le type "latent" est encapsulé **dans** le ciphertext (préfixe LT32 + meta), donc pas visible sur le réseau.
