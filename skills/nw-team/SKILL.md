---
name: nw-team
description: "Heavy 5-role cross-model orchestration engine (Host / Blue / Red / Coder / Verifier) with 2-round review or 3–5 round co-design. Use only for L2/L3 coupled or high-risk work. Fallback: cat ~/.agents/skills/nw-team/SKILL.md"
---

# nw-team · 5-Role Cross-Model Orchestration Protocol

> **Entry Gate (Prevent Overkill)**: Use **only** for L2/L3 tightly coupled, high-risk, or adversarial design work. Use `nw-loop` for routine single-track work, `nw-batch` for 5–20 independent units, and `nw-hunt` for 10x performance/slop audits.
> **Auto-Discovery**: Before starting, read repo `AGENTS.md`, `GLOSSARY.md` (if present), project `*-team`/`*-verify` skills, repo guard scripts, error logs, and `_review/STATE.md`.

## 1. Host & Dispatch Rules

Read [references/dispatch.md](references/dispatch.md) before hosting, co-designing, or dispatching workers.
- Start with zero-cost reconnaissance and minimal real-data probes. Separate `CLEAR` (ask only unblocked owner decisions) from `UNCLEAR` (research first, propose defaults). Overwrite `_review/STATE.md` (`≤ 40` lines) per phase; hand off via `nw-handoff` past ~25–30 turns.
- Default `designRounds = 2` (R1 critique → R2 resolution). For `3–5` co-design rounds, enforce per-round focus, living `PROPOSAL.md` + `DEBATE_LEDGER.md`, micro-probes on data disputes, early convergence when no new P0/P1 appears, and a mandatory **Design Gate** before coding.
- Explicitly set model and effort tier on every subagent: **keep Coders (including L2/L3), Blue, and L2 Red/Verifier at `medium`**; reserve `high` strictly for L3-Heavy R1 Red and 5-high-risk independent sign-off. Blue, Red, and Verifier are strictly read-only.
- Before every parallel wave, check machine-wide concurrency (`≤ 5` active subagents; respect `WAVE_THROTTLE`), verify shared resources & reverse-contract tests, inspect real `git diff` trees, pass `git diff --binary` patches to cross-tree reviewers, and open a fresh context for final independent verification.

## 2. Foundation vs MVP & L0–L3 Governance

- **Build solidly once**: (1) Cost/credit hard caps, (2) Zero data loss on formal/human-edited files (backup + SHA-256 input lock + read-after-write), (3) Anti-false-green checks, (4) Tenant/data isolation, (5) Real-data probes. **Defer to MVP+1**: 1% edge cases, P2 polish, premature abstractions.

| Level | Red Team | Verifier | Governance |
|---|---|---|---|
| **L0 Trivial** | No | No | Prefer `nw-loop`; run guard/tests directly |
| **L1 Routine** (`≤ 3` files, clear spec) | No | Yes (`medium`) | Direct implementation + dual-track verification |
| **L2 Core Logic / Multi-Module** | Yes (R1/R2 `medium`) | Yes (`medium`) | Probe → Blue/Red (Design Gate if 3–5 rounds) → Isolated coding → Dual-axis verify |
| **L3-Light** (Staging/source only, no live side effects) | Optional | Yes (`medium`) | Fast check on edge branches & regression tests |
| **L3-Heavy** (Touches any of the 5 high-risk boundaries) | Yes (R1 `high`, R2 `medium`) | Yes (`high`, cross-provider) | Stage & merge technical pass → list evidence & risks → **independent cross-model read-only review pass (`1+1` cap, no R3)** → **explicit human approval** → land |

## 3. Human Sign-Off Boundaries

- **Run continuously without pausing**: Reversible discovery, offline replays, isolated coding, P2 items, and execution inside an already-approved budget/scope guarded by hard code caps.
- **Must pause for human sign-off**:
  1. **Design Gate** (`designRounds >= 3` co-design freeze)
  2. **5 High-Risk Landings** (money/credits, formal/shared tables, external publish/messages, irreversible delete, relaxing core guardrails) — only after independent read-only review passes
  3. **Budget / Hash Anomalies** (unapproved spend, exceeded cap, or external file SHA-256 mismatch — hard halt, never silently retry)
  4. **Business Trade-offs & Human-Only Blockers** (credentials, login/CAPTCHA, 2 consecutive identical underlying failures)

## 4. Safeguards & 4-Point Closing Report

1. **80/20 & High-Signal Reporting**: P2 never blocks; report only milestones, unexpected root causes, subagent disagreements, route changes, or blockers. Erase conversational steering traces from standalone deliverables.
2. **External File SHA-256 Optimistic Lock**: Record path + SHA-256 + mtime in `input_hashes.json` before staging; re-verify right before formal writes and hard-abort on any external modification.
3. **4-Point Closing Summary** (run `thread_runs.py` before closing; append `nw-handoff` resume prompt on `HANDOFF_DUE`): (1) What completed (plain summary + paths + runtime proof + cleanup receipt), (2) Failures/limits, (3) Why stopped here, (4) Single decision needed from the human (or "None").

## Gotchas

- Never silently swap models when quota fails — pause, report, and ask before switching pools.
- If the Verifier used the same model as the Coder on an L3-Heavy change, dispatch a separate cross-model independent read-only reviewer before landing.
