# ai_cli/detect.py
import os, platform

def detect_shell(shell_opt: str | None = None) -> str:
    if shell_opt:
        s = shell_opt.lower()
        if s in ("bash","powershell"):
            return s
    # prefer SHELL env
    shell_env = os.environ.get("SHELL","").lower()
    if "bash" in shell_env or "git-bash" in shell_env:
        return "bash"
        
    # fallback by OS
    if platform.system().lower().startswith("win"):
        return "powershell"
    return "bash"
