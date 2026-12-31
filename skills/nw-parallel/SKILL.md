---
name: nw-parallel
description: "Split 2–4 heterogeneous modules with explicit interfaces into isolated git worktrees for parallel implementation and unified verification. Use nw-batch for 5+ homogeneous units. Fallback: cat ~/.agents/skills/nw-parallel/SKILL.md"
---

# nw-parallel · Conflict-Free Parallel Module Development

## 1. Pre-Flight Veto Gate (Serialize When in Doubt)

Do **not** split into parallel worktrees — execute serially with `nw-loop` instead — if any of the following hold:
- One agent can finish the task in `≤ 10` minutes (cold-start and merge overhead outweighs parallelism).
- There are `5+` homogeneous, independent units → use `nw-batch`.
- Subtasks edit overlapping core files, share a SQLite/state ledger, share mutable test snapshots, or contend for the same local port/browser session.
- Machine-wide concurrency is already saturated (`thread_runs.py` reports `WAVE_THROTTLE` with `≥ 5` running subagents) → shrink to `≤ 2` worktrees or run serially.

Read-only research does not need worktrees. Worktrees isolate Git working files only — never external databases or shared production tables.

## 2. Lock Exclusive Write Scopes & Shared Resources

- **Exclusive write whitelist**: Every modified file has at most **one** owner per wave. Before splitting, search for reverse-contract tests (such as `test_*mapping*` or registry completeness tests) and keep shared entry points, routers, guard scripts, and specs reserved for the lead agent's post-merge integration step.
- **Offline isolation & `.venv` reuse**: Child worktrees run offline unit tests only. Clean worktrees have no `.venv/` — point Python test commands to `<main-repo>/.venv/bin/python` read-only instead of reinstalling dependencies per worktree. Children must **never** write production tables, run `git commit/push`, or spawn nested subagents.

## 3. Dispatch Isolated Workers

1. Announce each worker's module, exclusive file whitelist, and verification command.
2. Dispatch all workers in one parallel batch using isolated worktrees (`isolation: "worktree"` or equivalent workspace isolation), explicitly specifying model and `medium` effort by default.
3. Every worker prompt must contain:
   1. Goal & explicit non-goals
   2. Exclusive write whitelist (`Write scope`)
   3. Forbidden paths & external side effects (`Do not touch`)
   4. Interface contract
   5. Exact offline verification command
   6. Return format (`Status / Changed / Verification / Remaining`) and hard ban on `git commit` or nested subagents

## 4. Lead Merge & Unified Verification

1. Inspect each worktree's real `git status` and `git diff`; reject or strip any out-of-scope edits.
2. Integrate into the main workspace; the lead agent updates shared entry points, guards, and docs.
3. Run `nw-verify` end-to-end. If integration touches any of the **5 high-risk boundaries**, stop in a staging state, run an independent cross-model read-only review, and wait for explicit human approval before landing.

## Gotchas

- Never run multiple write-capable subagents in the same shared working tree — always enforce worktree isolation.
- Never trust a worker's verbal file list; always verify the actual `git diff` before merging.
