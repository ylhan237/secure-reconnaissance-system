
import json
from pathlib import Path
STATE_DIR = Path('state')
STATE_DIR.mkdir(exist_ok=True)
REPLAY_FILE = STATE_DIR / 'replay.json'

class ReplayCache:
    def __init__(self):
        if REPLAY_FILE.exists():
            self.data = json.loads(REPLAY_FILE.read_text())
        else:
            self.data = {'max_counter_seen': 0}
            REPLAY_FILE.write_text(json.dumps(self.data))
    def assert_fresh(self, counter: int):
        if counter <= self.data['max_counter_seen']:
            raise ValueError('Replay detected')
    def commit(self, counter: int):
        if counter > self.data['max_counter_seen']:
            self.data['max_counter_seen'] = counter
            REPLAY_FILE.write_text(json.dumps(self.data))
