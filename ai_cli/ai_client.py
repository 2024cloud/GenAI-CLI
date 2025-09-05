# ai_cli/ai_client.py
import os
import json
from typing import Dict, Any
from openai import OpenAI
from ai_cli.utils import strip_code_fence

SYSTEM_PROMPT = """\
You are a command generation assistant. Convert the user's natural-language request into a list of precise shell commands for the target shell.

Rules:
- Target shell will be either "bash" or "powershell". Follow syntax accordingly.
- Prefer safe, idempotent commands when possible.
- If the user asks for git/docker/terraform/kubectl/aws-cli, include full commands with typical flags.
- Do not include explanations or prose in the output. Return only JSON.
- JSON schema:
  {
    "commands": ["<cmd1>", "<cmd2>", "..."],
    "warnings": ["<optional safety note 1>", "..."]
  }
- Use '&&' chaining sparingly; output separate commands whenever feasible.
- For PowerShell, do NOT prefix with 'powershell'; just native PS commands.
- Never include placeholders like <password>. If required values are missing, include a warning.
"""

def call_openai(prompt_text: str, target_shell: str, api_key: str, model: str = "gpt-4o-mini") -> Dict[str, Any]:
    if not api_key:
        raise RuntimeError("Missing API key")

    client = OpenAI(api_key=api_key)

    # Build user prompt
    user_prompt = f"Target shell: {target_shell}\nRequest: {prompt_text}\nReturn JSON only."

    # Proper "input" structure: use content type "input_text"
    call_base = {
        "model": model,
        "input": [
            {"role": "system", "content": [{"type": "input_text", "text": SYSTEM_PROMPT}]},
            {"role": "user", "content": [{"type": "input_text", "text": user_prompt}]}
        ],
        # you can set temperature here if desired, e.g. "temperature": 0.0
    }

    # Try response_format (newer SDKs) and gracefully fallback (older SDKs)
    try:
        kwargs = dict(call_base)
        kwargs["response_format"] = {"type": "json_object"}
        resp = client.responses.create(**kwargs)
    except TypeError:
        # older SDK doesn't accept response_format
        resp = client.responses.create(**call_base)
    except Exception as e:
        raise RuntimeError(f"OpenAI API call failed: {e}") from e

    # Extract textual output. Prefer output_text, fallback to resp.output structure.
    text = getattr(resp, "output_text", None)
    if not text:
        outputs = getattr(resp, "output", []) or []
        pieces = []
        for item in outputs:
            for content in getattr(item, "content", []):
                # content is often an object with .text or a dict
                t = getattr(content, "text", None) or (content.get("text") if isinstance(content, dict) else None)
                if t:
                    pieces.append(t)
        text = "\n".join(pieces)

    if not text:
        text = json.dumps(dict(resp), default=str)

    # Remove code fences like ```json ... ```
    text_clean = strip_code_fence(text)

    # Parse JSON and validate expected keys
    try:
        data = json.loads(text_clean)
    except json.JSONDecodeError:
        raise RuntimeError(f"Model output is not valid JSON. Raw output:\n{text}\n\nConsider forcing deterministic output (temperature=0) or tighten SYSTEM_PROMPT.")

    if not isinstance(data, dict) or "commands" not in data:
        raise RuntimeError(f"Model JSON missing required 'commands' key. Raw model JSON:\n{json.dumps(data, indent=2)}")

    return data
