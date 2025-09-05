# ai_cli/history.py
import json, pathlib
from typing import List

HISTORY_FILE = pathlib.Path.home() / ".ai_cli_history.json"
MAX_HISTORY = 50

def load_history() -> List[dict]:
    if HISTORY_FILE.exists():
        try:
            return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            return []
    return []

def save_history(history: List[dict]):
    history = history[-MAX_HISTORY:]
    HISTORY_FILE.write_text(json.dumps(history, indent=2), encoding="utf-8")
