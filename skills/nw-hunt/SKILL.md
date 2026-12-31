---
name: nw-hunt
description: "10x breakthrough hunting & adversarial cleanup engine. Use when stuck in 2% tweaks to find 10x performance/cost/flow wins or purge AI slop and flaky/useless tests. Fallback: cat ~/.agents/skills/nw-hunt/SKILL.md"
---

# nw-hunt · 10x Breakthrough Hunting & Adversarial Cleanup

> **Role**: Escape local 2% incremental tweaks using **10x anchor-breaking + measured baselines + pre-code adversarial Falsifier/Defender gates + High Win × Low Risk ranking**. Use `nw-loop` for known bugs and `nw-retro` for workflow telemetry.

## 1. Four Hunt Targets

1. **`perf / cost` (10x latency & spend hunting)**: Ask *"If a cracked senior engineer audited this, where is the 10x speedup or cost cut?"* Target startup, rendering, redundant DB/API round-trips, over-fetching, missing caches, oversized payloads, and idle jobs.
2. **`slop` (Full-repo AI junk code purge)**: Pre-screen with 0-token local scripts/AST and batch by module, then inspect **every** file against 6 LLM slop patterns (no lazy sampling, and no 10+ micro-subagent bursts): (1) always-green fake tests, (2) zero-logic pass-through wrappers, (3) code-restating comments, (4) dead pseudo-legacy shims, (5) unreachable defensive branches, (6) 3x duplicated logic.
3. **`tests / ci` (Flaky/useless test cleanup & 2x–4x CI speedup)**: Run suites 5–10x to surface flakiness and whitelist **Good Tests** (tests that caught real regressions in the last 30 days). Flag mock-only self-loops, static-type re-proofs, and framework tests; parallelize slow checks.
4. **`ux / flow` (10x workflow simplification)**: Eliminate manual copy-paste, redundant approval hops, and onboarding friction.

## 2. Four Iron Laws (Baseline First -> Adversarial Gate -> Isolated Proof)

1. **`No Number, No Theory`**: Measure the real baseline first (wall-clock latency, query/API call count, memory, exact deduplicated LOC to remove, suite duration & flake rate). Never refactor on vibes.
2. **Adversarial Gate Before Coding (`Don't code it yet`, batched `medium` by default)**:
   - **Perf/cost/refactor ideas -> Read-only Falsifier**: Batch candidates into `1` pass (or `≤ 3` `medium` waves) tasked with proving the idea won't work or breaks under adversarial conditions (huge tables, slow networks, concurrency races, stale caches). Escalate to `high` only for a single consolidated core-architecture critique. **Only survivors proceed to code.**
   - **Slop / dead-test deletion -> Read-only Defender**: Batched `medium` (never per-shard `high`), tasked with proving code is still needed across configs, CLIs, cron jobs, dynamic imports, cross-repo callers, and Good Tests. **Anything not proven unused stays or is flagged for confirmation.**
   - *If the user asked for a read-only audit only, stop here and deliver the **`High Win × Low Risk`** ranked table.*
3. **All-Phase Concurrency Throttle (`≤ 5` Machine-Wide) & Isolated Worktree Benchmarks**:
   - Across **all phases** (read-only scanning, Falsifier/Defender passes, and worktree benchmarks), check `thread_runs.py` before every wave and cap machine-wide running subagents at `≤ 5` (`3–5` per wave max; shrink or serialize on `WAVE_THROTTLE`). **Never** invoke unasked nested workflow fan-outs that bypass concurrency caps.
   - Benchmark surviving changes in isolated worktrees (`medium` effort by default; reuse `<main-repo>/.venv/bin/python` read-only) measuring before/after metrics AND worst-case stress inputs.
4. **Optional Wave-2 Dig, 2-Round Stall Stop & High-Risk Gate**:
   - Stop immediately after 2 consecutive rounds with no net-worthwhile win.
   - Lead verifies real `git diff` and measured wall-clock/cost deltas, delivering a **`High Win × Low Risk` leaderboard** (immediate gain, 30-day amortized savings, risk tier). Reversible zero-high-risk wins deliver directly; any change touching the **5 high-risk boundaries** stops in staging for **independent read-only review + explicit human approval** before landing. Run `thread_runs.py` before closing.

## Gotchas

- **Anti-gaming**: Benchmarks must use real production/historical samples — never weaken assertions to inflate scores, and discard branches where complexity outweighs measured gain.
- Never auto-merge/push, close external PRs/issues, or physically delete protected files without explicit authorization.
