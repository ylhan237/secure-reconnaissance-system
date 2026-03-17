
import json, threading
from pathlib import Path
LOCK = threading.Lock()
STATE_DIR = Path('state')
STATE_DIR.mkdir(exist_ok=True)
COUNTER_FILE = STATE_DIR / 'counter.json'

def _read():
    if COUNTER_FILE.exists():
        return json.loads(COUNTER_FILE.read_text())
    return {'counter': 0}

def _write(data: dict):
    COUNTER_FILE.write_text(json.dumps(data))

def next_counter() -> int:
    with LOCK:
        data = _read()
        data['counter'] += 1
        _write(data)
        return data['counter']
