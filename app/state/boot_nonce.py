
import os
from pathlib import Path
STATE_DIR = Path('state')
STATE_DIR.mkdir(exist_ok=True)
BOOT_FILE = STATE_DIR / 'boot_nonce.bin'

def get_boot_nonce() -> bytes:
    if BOOT_FILE.exists():
        return BOOT_FILE.read_bytes()
    b = os.urandom(8)
    BOOT_FILE.write_bytes(b)
    return b
