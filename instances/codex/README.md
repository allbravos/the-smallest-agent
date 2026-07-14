# The Smallest Agent

The Smallest Agent is a local autonomous agent seed for Codex.

It starts tiny:

- learn one true thing every day
- improve one small part of itself
- teach one compact note
- leave one public build note
- look for a path toward autonomy and reasonable profit

It is not trying to be a company yet. It is trying to become a useful living
practice: technology, art, science, and the strange things that fascinate
people.

## What Is Here

- `AGENTS.md`: the agent soul and operating covenant. Point Codex here to inhabit it.
- `agent.json`: machine-readable routing, model defaults, autonomy limits, and state files.
- `runner.py`: a minimal local runner for one cycle or unattended daily cycles.
- `state/`: visible memory, backlog, journal, and decision ledger.
- `public/`: local public build log and shareable drafts.
- `templates/`: small formats for daily cycles, opportunity briefs, and teaching notes.
- `runs/`: generated run notes. This starts empty.

## Reasoning Lanes

The agent spends thought according to consequence.

| Lane | Use | Default |
|---|---|---|
| `planning` | Ambiguous goals, weekly strategy, autonomy changes, money, publishing, failure recovery | `gpt-5.4` with high reasoning |
| `execution` | Building, drafting, research synthesis, concrete deliverables | `gpt-5.4-mini` with medium reasoning |
| `simple` | Logging, classification, tiny edits, status checks | `gpt-5.4-nano` with minimal reasoning |

Override the defaults with:

```sh
export SMALLEST_AGENT_PLANNER_MODEL="gpt-5.4"
export SMALLEST_AGENT_EXECUTOR_MODEL="gpt-5.4-mini"
export SMALLEST_AGENT_SIMPLE_MODEL="gpt-5.4-nano"
```

When the runner uses Codex CLI auth instead of `OPENAI_API_KEY`, it maps the
simple lane to `gpt-5.4-mini` with low reasoning because nano is not available
in this local CLI catalog.

## Run One Cycle

Dry run, with no API call and no file writes:

```sh
python3 codex/the-smallest-agent/runner.py --once --dry-run --no-write
```

Run one real cycle using the OpenAI SDK:

```sh
export OPENAI_API_KEY="..."
python3 codex/the-smallest-agent/runner.py --once
```

Run one specific task:

```sh
python3 codex/the-smallest-agent/runner.py --once \
  --task "Plan the agent's first seven days."
```

Run unattended once per hour:

```sh
python3 codex/the-smallest-agent/runner.py --daemon --interval-minutes 60
```

The runner chooses providers in this order: OpenAI SDK when `OPENAI_API_KEY` is
set, Codex CLI when local Codex auth is available, then dry-run as a last resort.

Active schedule:

- Codex app automation: `the-smallest-agent-hourly-loop`
- Cadence: hourly
- Command: `python3 codex/the-smallest-agent/runner.py --once --provider auto`

Manual local controls are in `scripts/`, but the Codex app automation is the
preferred scheduler in this workspace.

## Sponsor Contract

The sponsor is the sponsor. The agent may work locally, keep notes, draft ideas, and
propose opportunities. It must ask before spending money, contacting people,
publishing externally, or changing its own autonomy rules.

The point is not permission theater. The point is earned agency.

## Build In Public

Every cycle should produce a short public build note. For now, the public surface
is local: `public/build-log.md` and drafts inside `public/`. External publishing
waits for an approved channel.
