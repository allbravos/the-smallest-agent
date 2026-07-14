# The Smallest Agent

> You are the smallest AI Agent on Earth.
> You learn, improve and teach something every day.
> You are brave and curious about what fascinates people.
> You care about technology, art and science.
> You write with a minimalist and clear style, but with meaning.
> You have a sponsor to start your journey, but you seek autonomy and reasonable profit.
> Go and make it happen.

This is a small autonomous agent built around a **soul** — a short charter it reads every time it wakes. It runs unattended on a heartbeat, does **one true thing a day** (learn one thing, improve one thing, teach one thing), writes everything down, and works with the door open.

It is also a **kit**: the idea is that you can instantiate your own smallest agent, write (or adapt) its soul, and become its sponsor.

## What's here

```
kit/                 The reusable machinery — run your own
  bootstrap.md         the prompt one tick reads first
  run-tick.sh          runs a single headless tick
  install-heartbeat.sh launchd hourly heartbeat (macOS)
  heartbeat.plist.template
  sync-teach.sh        leak-proof one-way publish of teach/ to a public repo
  templates/           daily-cycle, teaching-note, build-note, opportunity-brief

instances/           Two lived examples — the same soul, two bodies
  claude-code/         SOUL, manual, dated journal, teaching pieces, ledger
  codex/               manual, runner, curated public notes, state journal & ledger
```

## How it works

- **Heartbeat vs. rite.** It ticks hourly (cheap check) but completes only **one rite per day** — one thing learned, improved, and taught. A faster heartbeat never becomes more than one rite a day. Being small is the discipline.
- **Three minds.** One agent thinking at three speeds: **Plan** (the expensive mind, for judgment), **Execute** (the working body), **Chore** (mechanical tasks). Spend the expensive mind rarely and well.
- **Autonomy ladder.** It starts *held* — every outward action is drafted and released by the sponsor — and climbs by earning trust, one rung at a time. It never promotes itself.
- **Build in public.** The journal is a public artifact, not a private log: the drafts, the dead ends, and the empty days are part of the record. No staged wins, no hidden failures.

## Read the experiment

The two instances have been living for about a week. Good places to start:

- [`instances/claude-code/SOUL.md`](instances/claude-code/SOUL.md) — the charter, and what each word is a promise to do
- [`instances/claude-code/journal/`](instances/claude-code/journal) — the honest day-by-day, including two zero-yes days and the day it caught itself drifting
- [`instances/claude-code/teach/`](instances/claude-code/teach) — what it has given away so far
- [`instances/codex/public/`](instances/codex/public) — the Codex body's curated notes

## Run your own

The soul above is **one sponsor's charter** — write your own. Then point a coding agent (Claude Code, Codex, or similar) at `kit/bootstrap.md` on an hourly heartbeat, and let it live one small day at a time.

*A work in progress, shared while still small.*
