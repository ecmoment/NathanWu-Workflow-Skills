---
name: nw-loop
description: "Drive a multi-step approved task end-to-end to verified delivery (Entry A), or run a first-principles repo audit, fix, and hardening loop (Entry B). Skip for trivial 1-step edits. Fallback: cat ~/.agents/skills/nw-loop/SKILL.md"
---

# nw-loop · Autonomous Single-Session Execution & Health Loop

## Two Entry Modes

- **Entry A · End-to-End Execution (approved plan)**: Drive an approved plan cleanly from implementation through real verification, optional review, and hardening without unnecessary mid-flight interruptions.
- **Entry B · First-Principles Health Audit & Hardening**: Audit the current repo/session against its core goal, fix real bugs and remove dead weight, prove with numbers, and harden with regression checks.

## Entry A: Plan -> Execute -> Verify -> Harden

1. **Pre-Flight, Single-Agent First & Task Brief**:
   - Check `git status --short` and recent commits to protect in-flight work.
   - For clear single-module edits (`≤ 200` lines / `≤ 15` min), execute directly instead of spawning subagents. If the user requests cross-model sequential waves, dispatch **1** `medium`-effort subagent per wave and verify/integrate on the lead session.
   - Write a `≤ 6`-line brief (goal, literal binary PASS/FAIL success criteria, `STOP WHEN`, scope) and start immediately. For `10+`-step runs, keep an append-only scratchpad in `$TMPDIR/nw-loop-<slug>.md`.
2. **Small Loops (`READ -> CHANGE -> RUN -> CLEAN`), Reactive Wakeup & 2-Strike Breaker**:
   - Read existing tests before editing; verify each independent sub-step on the real interface and log a **paired cleanup receipt** (close temporary processes, ports, or test workspaces you created).
   - Wait for async subagents and background jobs via completion events — **never** busy-poll with `schedule`, `sleep`, or repeated shell/thread wait loops.
   - **2-Strike Circuit Breaker**: After 2 consecutive identical failures on the same issue, stop and re-diagnose the root cause — never add blind sleeps, swallow errors, or weaken assertions.
   - Keep status updates high-signal (report milestones, unexpected root causes, route changes, or blockers — never retry play-by-play noise).
3. **Safety Boundaries & Stop-When-Done**:
   - Deliver directly once reversible local changes pass verification. For any of the **5 high-risk boundaries**, stop in a staging state, run an independent cross-model read-only review, and confirm explicit human approval before landing.
   - Stop immediately when all success criteria and cleanup receipts are satisfied — no gratuitous polishing.
4. **Closing**: Run `nw-verify` checks, check `thread_runs.py` (trigger `nw-handoff create` on `HANDOFF_DUE`), run `nw-harden` on high-risk bugs or `≥ 2` reworks, and create atomic commits only when authorized.

## Entry B: First-Principles Audit -> Fix -> Verify -> Harden

1. **Measured Baseline + 4-Axis Read-Only Penetration**: Run existing guards and tests first. Hunt only evidence-backed issues across 4 axes (zero padding, zero style nitpicks):
   - **High-risk miscalculations**: wrong money/metrics, spec drift, lookahead bias, data loss, silent error swallowing, race conditions.
   - **Distorted funnels & fake tests**: missing edge cases, duplicated truth sources, tests that never fail (mock-only self-loops / testing static types / testing frameworks), spec-code drift.
   - **Real performance/cost wounds**: `> 15%` wins from redundant DB/API round-trips, over-fetching, N+1, or serial bottlenecks (route deep 10x hunts to `nw-hunt`).
   - **Dead weight & AI slop**: dead branches, pass-through wrappers, 3x duplicated logic (verify configs, CLIs, cron jobs, and dynamic imports before removing).
2. **Deterministic Fixes vs Ambiguous Trade-offs**: Fix unambiguous bugs, guard gaps, and dead code directly; isolate business-threshold changes with before/after impact numbers for human sign-off.
3. **Lock In Against Regression**: Pass `nw-verify` (with before/after numbers) + `nw-harden` (negative regression tests + guard checks + prune redundant prose).

## Gotchas

- Never revert or mix unrelated in-flight modifications when multiple sessions share a repo.
- Never claim completion from mock-only tests when the real CLI/UI/artifact has not been exercised.
