
import os
from binascii import unhexlify
DEFAULT_KEY_HEX = '00112233445566778899aabbccddeeff'

def get_secure_key() -> bytes:
    key_hex = os.getenv('SRP_MASTER_KEY_HEX', DEFAULT_KEY_HEX).strip()
    key = unhexlify(key_hex)
    if len(key) != 16:
        raise ValueError('Clé AES-128 invalide: 16 octets (32 hex) requis')
    return key
