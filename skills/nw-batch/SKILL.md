---
name: nw-batch
description: "Flat wave-based parallel batch engine for 5–20 independent homogeneous units (migrations, test backfills, refactors) in isolated worktrees with single-approval execution. Fallback: cat ~/.agents/skills/nw-batch/SKILL.md"
---

# nw-batch · Flat Wave-Based Parallel Batching

> **Model**: 1 coordinator + N flat worktree workers, no multi-role ceremony, **1 upfront manifest approval**.

## 1. Entry Veto Gate & Parallel Safety Check

Route elsewhere if any condition applies:
- Single agent can finish in `≤ 15` minutes → `nw-loop`.
- Fewer than `5` units or heterogeneous modules needing interface contracts → `nw-parallel`.
- Tightly coupled L2/L3 changes, new high-risk business logic, or production table writes → `nw-team`.
- Repo-wide signature renames that cannot pass tests per batch → serialize as **Expand (add new compatible path) → Batch Migrate → Contract (remove old)**.

**Parallel Safety Check**: Audit hidden shared write surfaces beyond explicit files (shared schemas/types, lockfiles, SQLite ledgers, local ports, browser sessions, API rate limits, and reverse-contract tests like `test_*mapping*`). Move only conflicting units to serial integration without blocking independent units.

## 2. Four-Step Execution Flow

1. **Single Read-Only Scan & Manifest**: Use 1–2 batched read commands to split work into **5–20 evenly sized independent units** (merge tiny units so cold-start overhead stays small). Present one table for approval:
   - `Unit | Exclusive Write Scope | Verification Command | Serial / Notes`
2. **Wave Dispatch (`3–5` per wave, machine-wide `≤ 5`)**:
   - Check machine-wide concurrency (`thread_runs.py` if available; on `WAVE_THROTTLE`, cap wave at `≤ 2` or pause).
   - Dispatch isolated worktree workers (`medium` effort by default) with 6 elements: (1) Goal & non-goals, (2) Exclusive write whitelist, (3) Hard redlines (no shared entry edits, no production writes, no `git commit`, no nested subagents), (4) Read-only reference paths, (5) Offline test command, (6) `STOP WHEN` (tests pass + `≤ 250`-word report with paths & exit code).
3. **Fresh-Worker Invariant & Circuit Breaker**: One worker per unit, retired immediately upon completion — never reuse a worker across units. On out-of-scope writes, semantic collisions, or 2 consecutive identical underlying failures, cancel remaining wave tasks immediately, preserve completed work, and switch to serial diagnosis.
4. **Real-Tree Merge & Final Verification**:
   - Verify every unit's actual `git status` and `git diff` (never trust verbal summaries).
   - Merge sequentially, update shared entry points/guards on the main branch, run `nw-verify` full regression, and clean up temporary worktrees.
   - If the batch touches any of the **5 high-risk boundaries**, stop in staging and require an **independent read-only review + explicit human approval** before landing.

## Gotchas

- Clean worktrees lack `.venv/` and untracked caches: reuse `<main-repo>/.venv/bin/python` read-only for Python tests instead of reinstalling packages per worktree.
- Never copy secrets or `.env` files into worktrees; pass read-only fixture paths instead.
- Only the coordinator commits; workers must never run `git commit` or `git push`.
