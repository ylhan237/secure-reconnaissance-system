
import shutil, os, time
from pathlib import Path
import pytest

@pytest.fixture(autouse=True)
def clean_state(tmp_path, monkeypatch):
    # Nettoie le dossier state/ entre les tests pour éviter interférences (counter/replay)
    s = Path('state')
    if s.exists():
        shutil.rmtree(s)
    s.mkdir(exist_ok=True)
    yield
    # optionnel: cleanup après
