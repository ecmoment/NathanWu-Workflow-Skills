# nw-team · Hosting & Dispatch Reference

## 0. First-Principles Hosting Protocol

1. **Pre-Flight Discovery & `CLEAR / UNCLEAR` Split**:
   - Run zero-cost reconnaissance first (inventory local data, tool interfaces, cache hit rates, and 1 minimal probe).
   - If the goal is `CLEAR`, use design-tree frontier questioning — never ask lookupable facts, ask only unblocked owner decisions with recommended defaults.
   - If `UNCLEAR`, research first and propose sensible defaults instead of pushing research back onto the user.
   - Establish 4 upfront anchors: (1) 3–5 step roadmap, (2) scope & explicit non-goals, (3) binary pass/fail acceptance criteria, (4) minimal probe evidence.
2. **Two Blue/Red Modes**:
   - **Standard (`designRounds = 2`)**: R1 adversarial critique → R2 resolution, hard-capped at 2 rounds.
   - **Co-Design (`designRounds = 3..5`)**: Enforce 4 guardrails:
     1. *Per-round focus*: R1 core foundation & spec → R2–R3 blind spots & sample reconciliation → R4–R5 convergence & freeze.
     2. *Living documents*: Maintain `_review/<scope>/PROPOSAL.md` (`v1 -> vN`) and `DEBATE_LEDGER.md` (`OPEN / RESOLVED / DEFERRED_P2 / NEED_HUMAN`) so settled consensus is never re-litigated without new evidence.
     3. *Micro-probe tie-breaker*: After 1 round of debate over data coverage or metric validity, run a 0-cost or `≤ 5`-sample real probe to settle it with facts.
     4. *Early convergence & Design Gate*: Stop early when a round produces zero new P0/P1 findings; pause at a 1-screen freeze summary for human confirmation before coding.
3. **Course Correction & Compact Decision Cards**:
   - Reroute reversible technical dead-ends automatically; escalate scope/budget/threshold changes with explicit assumptions and `≤ 3` options (recommended option first + downside if wrong).
   - Overwrite `_review/STATE.md` (`≤ 40` lines) per major phase; trigger `nw-handoff` past ~25–30 turns.

## 1. Five-Role Dispatch Matrix

| Role | Default Effort | Permissions & Core Responsibility |
|---|---|---|
| **Host (Coordinator)** | Lead session | Reconnaissance, living docs, micro-probes, wave throttling (`≤ 5` machine-wide), real `git diff` verification, merge & closing report |
| **Blue (Designer)** | `medium` | **Strictly read-only**: Audit error logs, separate solid foundations vs MVP, produce vertical-slice task graph (`Blocked by` + exclusive write scopes, `≤ 150` lines) |
| **Red (Critic)** | L2 `medium`; L3-Heavy R1 `high`, R2 `medium` | **Strictly read-only, dual-axis**: Report **Spec/Business Axis** and **Engineering/Redline Axis** separately; classify P0/P1/P2 (P2 never blocks) |
| **Coder (Implementer)** | `medium` (all levels) | **Fresh-worker invariant**: 1 unit = 1 fresh isolated worktree, retired immediately; edit whitelist only, add negative regression tests |
| **Verifier (QA / Sign-Off)** | L1/L2 `medium`; L3-Heavy `high` (cross-provider) | **Strictly read-only, dual-axis + dual-track**: (1) Engineering track (real diff, guards, tests, read-after-write, zero pollution); (2) Usage track (real UI/CLI + paired cleanup receipt) |

## 2. Six-Element Dispatch Contract

Every delegated subagent task must include:
1. **Single goal & explicit non-goals**
2. **Exact input file paths / line anchors** (plus `PROPOSAL.md` / `DEBATE_LEDGER.md` in co-design)
3. **Exclusive write whitelist & hard redlines** (or explicit `READ-ONLY`)
4. **Literal verification commands & business checklist**
5. **Hard `STOP WHEN` condition**
6. **Async execution + batched reads + `≤ 400`-word structured return**

## 3. Wave Parallelism & Worktree Review Hygiene

- Run `thread_runs.py` before dispatching a wave; keep machine-wide running subagents `≤ 5` (`3–5` per wave max; shrink to `≤ 2` or serialize on `WAVE_THROTTLE`).
- Run Parallel Safety Check (shared tables, SQLite, lockfiles, ports, reverse-contract tests) and serialize only truly conflicting units.
- Reuse `<main-repo>/.venv/bin/python` read-only in Python worktrees; pass `git diff --binary` patches to cross-tree reviewers; never reuse a Coder context as its own Verifier.
