# AI CLI (Natural Language → Shell Commands)

A cross-platform CLI that translates natural language into **Bash** or **PowerShell** commands using the **OpenAI Responses API**. Works in **dry-run** or **execute** mode, and supports common DevOps tasks (git, docker, terraform, kubectl, etc.).

## Quick Start

### 1) Install (recommended via `pipx`)
```bash
pip install --upgrade pip pipx
pipx install /path/to/this/project  # or: pipx install . (from project root)
# alternatively
pip install .
```

### 2) Configure OpenAI API key
Set your `OPENAI_API_KEY` as an environment variable.

**macOS/Linux (bash/zsh):**
```bash
echo 'export OPENAI_API_KEY="sk-REPLACE_ME"' >> ~/.bashrc
source ~/.bashrc
# or for zsh
echo 'export OPENAI_API_KEY="sk-REPLACE_ME"' >> ~/.zshrc
source ~/.zshrc
```

**Windows (PowerShell):**
```powershell
setx OPENAI_API_KEY "sk-REPLACE_ME"
# restart your terminal session to pick up the variable
```

Optionally set a model (defaults to `gpt-4o-mini`):
```bash
export OPENAI_MODEL="gpt-4o-mini"
```

### 3) Use it
Dry-run (default):
```bash
ai "create a new git branch called feature/login from main and push it"
```

Execute the commands:
```bash
ai "stash uncommitted changes, pull latest, and re-apply the stash" --exec
```

Choose shell explicitly:
```bash
ai "list all containers and remove the stopped ones" --shell bash
ai "set system proxy to http://proxy:8080 and verify" --shell powershell
```

## Safety
- The tool asks for confirmation before potentially destructive operations.
- Use `--yes` to bypass confirmations in CI.
- Review suggested commands carefully, especially when using `--exec`.

## Notes
- Requires Python 3.9+.
- The CLI uses the **OpenAI Responses API** via the `openai` Python SDK.
