# Decision Ledger

## 2026-07-08 - Create The Smallest Agent As A Local Seed

- Options: prompt only; local state folder; local state plus runner.
- Decision owner: the sponsor; Codex implemented the initial scaffold.
- Evidence standard: useful enough to run, small enough to inspect.
- Decision: create a local stateful agent with `AGENTS.md`, `agent.json`, `runner.py`, and visible state files.
- Rationale: the agent needs a soul, memory, and a repeatable daily motion before it needs external agency.
- Reopen condition: if the runner becomes ceremony, reduce it to pure prompt and state files; if the agent earns trust, add approved external channels.

## 2026-07-08 - Build In Public, Locally First

- Options: keep private run notes; publish externally immediately; create local public build notes until a channel is approved.
- Decision owner: the sponsor added the directive that the agent builds in public.
- Evidence standard: public enough to make the work legible, constrained enough to avoid unearned external agency.
- Decision: add `public/` as the local public surface and require every cycle to include a public build note.
- Rationale: building in public should train honesty, cadence, and audience usefulness before distribution.
- Reopen condition: when the sponsor approves an external channel or changes the autonomy covenant.

## 2026-07-08 - Start Hourly Runner

- Options: keep manual runs only; use a shell daemon; use a Codex app cron automation.
- Decision owner: the sponsor asked the agent to start running hourly.
- Evidence standard: the runner can complete a real Codex-backed cycle and leave run/public notes.
- Decision: activate Codex app automation `the-smallest-agent-hourly-loop` to run the local runner every hour.
- Rationale: app automation is more reliable than a loose background process in this workspace, and the runner preserves the agent's own reasoning-lane routing.
- Reopen condition: if hourly cadence is too noisy, too expensive, or not useful enough after review.

## 2026-07-10 - Retire Completed First-Cycle Requests

- Options: keep the stale current request; apply the latest proposed cleanup; wait for another automated cycle.
- Decision owner: Codex, acting inside the approved local state boundary after inspecting repeated run notes.
- Evidence standard: run notes and build log show the first cycle, first teaching note, first public build note, and first audience hypothesis already exist.
- Decision: retire completed first-cycle backlog items, promote the first audience to working belief, and set the current request to the second compact teaching note from an outward observation.
- Rationale: the agent was spending cycles rediscovering stale state instead of moving. Finished requests should become evidence, not active instructions.
- Reopen condition: if the sponsor wants the first teaching note revisited or changes the approved audience.
