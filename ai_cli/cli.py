from typing import List, Optional
import typer
from rich import print as rprint
from rich.panel import Panel

# 🔹 Absolute imports for reliability
from ai_cli.config import resolve_api_key
from ai_cli.detect import detect_shell
from ai_cli.ai_client import call_openai
from ai_cli.history import load_history, save_history
from ai_cli.runner import run_commands


app = typer.Typer()


@app.command()
def main(
    request: List[str] = typer.Argument(None, help="Natural language request, e.g., create a new git branch and push it"),
    shell: Optional[str] = typer.Option(None, "--shell", "-s", help="Target shell: bash | powershell"),
    exec: bool = typer.Option(False, "--exec", help="Execute the generated commands"),
    yes: bool = typer.Option(False, "--yes", "-y", help="Assume yes for confirmations (use with --exec)"),
    model: Optional[str] = typer.Option(None, "--model", "-m", help="Override OPENAI_MODEL (default: gpt-4o-mini)"),
    api_key: Optional[str] = typer.Option(None, "--api-key", help="Provide API key (overrides env/config)"),
    history: bool = typer.Option(False, "--history", help="Show saved history and exit"),
    history_detail: Optional[int] = typer.Option(None, "--history-detail", "-hd", help="Show details for history index N and exit"),
):
    """
    LLM-powered CLI assistant.
    """
    target_shell = detect_shell(shell)

    # ✅ Resolve API key (CLI flag > config > env var)
    key = resolve_api_key(api_key)
    if not key:
        raise SystemExit("Missing OpenAI API key. Set OPENAI_API_KEY, use --api-key, or save it in ~/.ai_cli_config.json")

    # ---------------------------
    # Handle history early exits
    # ---------------------------
    if history or history_detail is not None:
        hist = load_history()
        if not hist:
            rprint("[yellow]No history found.[/yellow]")
            raise SystemExit(0)

        if history:
            rprint("[bold]Prompt history:[/bold]")
            for i, entry in enumerate(hist, 1):
                rprint(f"[cyan]{i}.[/cyan] {entry.get('prompt','')}")
            raise SystemExit(0)

        if history_detail is not None:
            idx = history_detail - 1
            if idx < 0 or idx >= len(hist):
                rprint(f"[red]Invalid history index {history_detail}. Valid range: 1..{len(hist)}[/red]")
                raise SystemExit(1)
            entry = hist[idx]
            rprint(Panel.fit(entry.get("prompt", ""), title=f"History {history_detail}: prompt", border_style="cyan"))
            cmds = entry.get("commands", [])
            if not cmds:
                rprint("[yellow](no commands stored for this entry)[/yellow]")
            else:
                rprint(Panel.fit("\n".join(cmds), title=f"History {history_detail}: commands", border_style="green"))
            raise SystemExit(0)

    # ---------------------------
    # Build request text
    # ---------------------------
    if request:
        request_text = " ".join(request)
    else:
        # Interactive mode
        rprint("[bold]Enter your request (Enter twice to submit, '!!' to view history, '!n' to reuse entry n, Ctrl+C to quit):[/bold]")
        lines = []
        request_text = ""
        try:
            while True:
                line = input("> ").strip()
                if not line:  # empty line ends input
                    break

                if line == "!!":
                    hist = load_history()
                    if not hist:
                        rprint("[yellow]No history yet.[/yellow]")
                        continue
                    for i, entry in enumerate(hist, 1):
                        rprint(f"[cyan]{i}.[/cyan] {entry['prompt']}")
                    continue

                if line.startswith("!"):
                    try:
                        idx = int(line[1:]) - 1
                        hist = load_history()
                        if 0 <= idx < len(hist):
                            request_text = hist[idx]["prompt"]
                            rprint(f"[green]Reusing history:[/green] {request_text}")
                            lines = []
                            break
                        else:
                            rprint("[red]Invalid history index[/red]")
                    except ValueError:
                        rprint("[red]Invalid history command[/red]")
                    continue

                lines.append(line)
        except KeyboardInterrupt:
            raise SystemExit(0)

        if not request_text:
            request_text = " ".join(lines)

    # ---------------------------
    # Call OpenAI + Save History
    # ---------------------------
    data = call_openai(request_text, target_shell, api_key=key, model=model or "gpt-4o-mini")
    commands = data.get("commands", [])
    warnings = data.get("warnings", [])

    hist = load_history()
    hist.append({"prompt": request_text, "commands": commands})
    save_history(hist)

    if warnings:
        rprint(Panel.fit("\n".join(warnings), title="Warnings", border_style="yellow"))

    rprint(Panel.fit("\n".join(commands) if commands else "(no commands)", title="Suggested Commands", border_style="green"))

    if exec and commands:
        run_commands(commands, target_shell, assume_yes=yes)


def cli():
    app()

if __name__ == "__main__":
    cli()
