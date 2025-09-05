# ai_cli/utils.py
import re

def strip_code_fence(s: str) -> str:
    if not s:
        return s
    s = s.strip()
    # remove fenced blocks ```json ... ```
    m = re.search(r"```(?:\w+)?\n(.*)```", s, flags=re.S)
    if m:
        return m.group(1).strip()
    return s
