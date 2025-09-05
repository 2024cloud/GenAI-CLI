# ai_cli/runner.py
import subprocess
from rich.panel import Panel
from rich import print as rprint
from rich.prompt import Confirm

DESTRUCTIVE_PATTERNS = ["rm -rf /","mkfs","dd if=","del /s","Remove-Item -Recurse -Force"]

def looks_destructive(cmd: str) -> bool:
    s = cmd.lower()
    return any(p in s for p in DESTRUCTIVE_PATTERNS)

def run_commands(commands, shell_name, assume_yes=False):
    for cmd in commands:
        if looks_destructive(cmd) and not assume_yes:
            ok = Confirm.ask(f"[red]Destructive-looking command detected[/red]:\n[bold]{cmd}[/bold]\nProceed?", default=False)
            if not ok:
                rprint("[yellow]Skipped.")
                continue
        rprint(Panel.fit(cmd, title=f"Executing ({shell_name})"))
        if shell_name == "bash":
            proc = subprocess.run(cmd, shell=True, executable="/bin/bash")
        else:
            proc = subprocess.run(["powershell","-NoLogo","-NoProfile","-Command", cmd])
        if proc.returncode != 0:
            raise SystemExit(proc.returncode)
