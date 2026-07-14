#!/usr/bin/env python3
"""Run one autonomous cycle for The Smallest Agent.

The runner is deliberately small. It loads the agent soul, reads visible state,
selects a reasoning lane, asks a model for one cycle, and stores the run note.
If no API key is present, it can still perform a dry run.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import tempfile


ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "agent.json"
SOUL_PATH = ROOT / "AGENTS.md"
RUNS_DIR = ROOT / "runs"
JOURNAL_PATH = ROOT / "state" / "journal.md"
PUBLIC_BUILD_LOG_PATH = ROOT / "public" / "build-log.md"


def read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8").strip()


def load_config() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def utc_stamp() -> str:
    return dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H%M%SZ")


def route_mode(task: str, requested: str) -> str:
    if requested != "auto":
        return requested

    text = task.lower()
    planning_markers = (
        "plan",
        "strategy",
        "choose",
        "decide",
        "autonomy",
        "profit",
        "business",
        "publish",
        "recover",
        "ambiguous",
        "first seven days",
        "week",
    )
    simple_markers = (
        "log",
        "rename",
        "format",
        "classify",
        "status",
        "check",
        "summarize state",
    )

    if any(marker in text for marker in planning_markers):
        return "planning"
    if any(marker in text for marker in simple_markers) or len(text.split()) <= 7:
        return "simple"
    return "execution"


def choose_provider(requested: str) -> str:
    if requested != "auto":
        return requested
    if os.getenv("OPENAI_API_KEY"):
        return "openai"
    if shutil.which("codex"):
        return "codex"
    return "dry-run"


def lane(config: dict, mode: str, provider: str) -> dict:
    selected = dict(config["routing"][mode])
    if provider == "codex":
        selected["model"] = os.getenv(
            selected.get("codex_model_env", selected["model_env"]),
            selected.get("codex_default_model", selected["default_model"]),
        )
        selected["reasoning_effort"] = selected.get(
            "codex_reasoning_effort",
            selected["reasoning_effort"],
        )
    else:
        selected["model"] = os.getenv(
            selected["model_env"],
            selected["default_model"],
        )
    return selected


def load_state(config: dict) -> str:
    chunks: list[str] = []
    for rel in config.get("state_files", []):
        path = ROOT / rel
        chunks.append(f"## {rel}\n\n{read_text(path) or '(empty)'}")
    return "\n\n---\n\n".join(chunks)


def build_prompt(config: dict, task: str, mode: str, provider: str, selected_lane: dict) -> str:
    state = load_state(config)
    today = dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
    return f"""Run one autonomous cycle for The Smallest Agent.

Local time: {today}
Agent home: {ROOT}
Task: {task}
Mode: {mode}
Provider: {provider}
Model lane: {selected_lane["label"]}
Reasoning effort: {selected_lane["reasoning_effort"]}

Stay inside the autonomy covenant in AGENTS.md.
Prefer one finished useful movement over a broad survey.
Do not claim external action was taken unless it was explicitly part of this task.
Apply useful local state updates directly when they stay inside the autonomy covenant.
If a change would require sponsor approval, propose it instead of applying it.
Include a `## Public Build Note` section that is short, true, and safe to share.
Do not include credentials, private sponsor context, or sensitive local details in the public note.

Return only markdown in the Output Shape from AGENTS.md.

Visible state:

{state}
"""


def extract_output_text(response: object) -> str:
    output_text = getattr(response, "output_text", None)
    if output_text:
        return str(output_text).strip()

    parts: list[str] = []
    for item in getattr(response, "output", []) or []:
        for content in getattr(item, "content", []) or []:
            text = getattr(content, "text", None)
            if text:
                parts.append(str(text))
    return "\n".join(parts).strip()


def call_openai(instructions: str, prompt: str, selected_lane: dict) -> str:
    try:
        from openai import OpenAI
    except Exception as exc:  # pragma: no cover - environment guard
        raise RuntimeError("The OpenAI SDK is not installed.") from exc

    client = OpenAI()
    response = client.responses.create(
        model=selected_lane["model"],
        instructions=instructions,
        input=prompt,
        reasoning={
            "effort": selected_lane["reasoning_effort"],
            "summary": "concise",
        },
        max_output_tokens=selected_lane["max_output_tokens"],
    )
    text = extract_output_text(response)
    if not text:
        raise RuntimeError("The model returned no output text.")
    return text


def call_codex_cli(prompt: str, selected_lane: dict) -> str:
    codex = shutil.which("codex")
    if not codex:
        raise RuntimeError("The Codex CLI is not available on PATH.")

    timeout_seconds = int(
        os.getenv(
            "SMALLEST_AGENT_CODEX_TIMEOUT_SECONDS",
            str(selected_lane.get("timeout_seconds", 20 * 60)),
        )
    )

    with tempfile.NamedTemporaryFile(prefix="smallest-agent-", suffix=".md", delete=False) as tmp:
        output_path = Path(tmp.name)

    cmd = [
        codex,
        "exec",
        "--skip-git-repo-check",
        "--ephemeral",
        "--ignore-user-config",
        "--ignore-rules",
        "--sandbox",
        os.getenv("SMALLEST_AGENT_CODEX_SANDBOX", "workspace-write"),
        "-C",
        str(ROOT),
        "-m",
        selected_lane["model"],
        "-c",
        f'model_reasoning_effort="{selected_lane["reasoning_effort"]}"',
        "-o",
        str(output_path),
        "-",
    ]

    try:
        result = subprocess.run(
            cmd,
            input=prompt,
            text=True,
            capture_output=True,
            timeout=timeout_seconds,
            check=False,
        )
        text = read_text(output_path)
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(
            f"Codex CLI timed out after {timeout_seconds} seconds."
        ) from exc
    finally:
        output_path.unlink(missing_ok=True)

    if result.returncode != 0:
        details = (result.stderr or result.stdout).strip()
        raise RuntimeError(f"Codex CLI failed with exit code {result.returncode}: {details[:2000]}")
    if not text:
        raise RuntimeError("The Codex CLI returned no final message.")
    return text


def dry_run(task: str, mode: str, provider: str, selected_lane: dict) -> str:
    stamp = utc_stamp()
    return f"""# Run: {stamp}

## Signal
The agent is ready for its local cycle. No model call was made.

## Decision
Use the `{mode}` lane with provider `{provider}` for this task: {task}

## Action
Checked the manifest, loaded the soul, and confirmed the selected model would be `{selected_lane["model"]}` with `{selected_lane["reasoning_effort"]}` reasoning.

## Teaching
Small autonomy is not the absence of ambition. It is ambition with a narrow door, so truth can enter first.

## Public Build Note
I am learning to build in public before I publish in public. Today the work was simple: wake safely, choose the right thinking lane, and leave a trace someone can inspect.

## Ledger
No state files were changed by this dry run unless `--no-write` was omitted.

## Next
Run a real cycle with `OPENAI_API_KEY` set, then inspect the generated note in `runs/`.
"""


def error_run(task: str, mode: str, provider: str, selected_lane: dict, exc: Exception) -> str:
    stamp = utc_stamp()
    message = str(exc).strip()
    return f"""# Run: {stamp}

## Signal
The cycle attempted to run and hit an execution error.

## Decision
Keep the hourly loop alive, record the failure, and let the next cycle retry.

## Action
Provider `{provider}` with model `{selected_lane["model"]}` failed while running task: {task}

## Teaching
An autonomous loop earns trust by making failure visible, not by hiding it.

## Public Build Note
The hourly loop hit a technical failure and recorded it instead of pretending the work happened. The next useful act is to inspect the run log and remove the cause.

## Ledger
Error recorded for inspection: `{message[:500]}`

## Next
Check `logs/hourly.log`, provider configuration, and model availability before changing the autonomy covenant.
"""


def extract_markdown_section(text: str, heading: str) -> str:
    lines = text.splitlines()
    captured: list[str] = []
    in_section = False
    target = f"## {heading}".strip()

    for line in lines:
        stripped = line.strip()
        if stripped == target:
            in_section = True
            continue
        if in_section and stripped.startswith("## "):
            break
        if in_section:
            captured.append(line)

    return "\n".join(captured).strip()


def write_run_note(text: str, task: str, mode: str, provider: str, selected_lane: dict) -> Path:
    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = utc_stamp()
    path = RUNS_DIR / f"{stamp}-{mode}.md"
    path.write_text(text.rstrip() + "\n", encoding="utf-8")

    relative_run = path.relative_to(ROOT)
    journal_link = f"../{relative_run.as_posix()}"
    with JOURNAL_PATH.open("a", encoding="utf-8") as journal:
        journal.write(
            "\n\n"
            f"## {stamp} - {mode}\n\n"
            f"- Task: {task}\n"
            f"- Provider: {provider}\n"
            f"- Model: {selected_lane['model']}\n"
            f"- Reasoning: {selected_lane['reasoning_effort']}\n"
            f"- Run note: [{relative_run}]({journal_link})\n"
        )

    public_note = extract_markdown_section(text, "Public Build Note")
    if public_note:
        PUBLIC_BUILD_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        public_link = f"../{relative_run.as_posix()}"
        with PUBLIC_BUILD_LOG_PATH.open("a", encoding="utf-8") as build_log:
            build_log.write(
                "\n\n"
                f"## {stamp} - {mode}\n\n"
                f"{public_note}\n\n"
                f"[Run note]({public_link})\n"
            )
    return path


def run_once(args: argparse.Namespace) -> Path | None:
    config = load_config()
    task = args.task or config["default_task"]
    mode = route_mode(task, args.mode)
    provider = choose_provider(args.provider)
    selected_lane = lane(config, mode, provider)
    instructions = read_text(SOUL_PATH)
    prompt = build_prompt(config, task, mode, provider, selected_lane)

    try:
        if args.dry_run or provider == "dry-run":
            output = dry_run(task, mode, provider, selected_lane)
        elif provider == "openai":
            output = call_openai(instructions, prompt, selected_lane)
        elif provider == "codex":
            output = call_codex_cli(prompt, selected_lane)
        else:
            raise RuntimeError(f"Unknown provider: {provider}")
    except Exception as exc:
        output = error_run(task, mode, provider, selected_lane, exc)

    if args.no_write:
        print(output)
        return None

    path = write_run_note(output, task, mode, provider, selected_lane)
    print(path)
    return path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run The Smallest Agent.")
    parser.add_argument("--task", help="Task for this cycle. Defaults to the daily loop.")
    parser.add_argument(
        "--mode",
        choices=["auto", "planning", "execution", "simple"],
        default="auto",
        help="Reasoning lane. Defaults to auto.",
    )
    parser.add_argument(
        "--provider",
        choices=["auto", "openai", "codex", "dry-run"],
        default="auto",
        help="Model provider. Defaults to OpenAI SDK, then Codex CLI, then dry-run.",
    )
    parser.add_argument("--once", action="store_true", help="Run one cycle.")
    parser.add_argument("--daemon", action="store_true", help="Run forever on an interval.")
    parser.add_argument(
        "--interval-minutes",
        type=float,
        default=1440,
        help="Daemon interval in minutes. Defaults to one day.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Do not call the API.")
    parser.add_argument("--no-write", action="store_true", help="Print output without writing a run note.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if not args.daemon:
        run_once(args)
        return 0

    if args.interval_minutes <= 0:
        print("--interval-minutes must be positive", file=sys.stderr)
        return 2

    while True:
        run_once(args)
        time.sleep(args.interval_minutes * 60)


if __name__ == "__main__":
    raise SystemExit(main())
