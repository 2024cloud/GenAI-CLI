# ai_cli/config.py
import os, json, pathlib
from typing import Optional

CONFIG_FILE = pathlib.Path.home() / ".ai_cli_config.json"

def load_config() -> dict:
    if CONFIG_FILE.exists():
        try:
            return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}

def resolve_api_key(cli_key: Optional[str]) -> Optional[str]:
    # precedence: CLI flag > config file > env var
    if cli_key:
        return cli_key
    cfg = load_config()
    key = cfg.get("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY")
    return key

def save_api_key_to_config(key: str):
    cfg = load_config()
    cfg["OPENAI_API_KEY"] = key
    CONFIG_FILE.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
