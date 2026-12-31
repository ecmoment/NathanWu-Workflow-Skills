---
name: nw-harden
description: "After high-risk bugs or >=2 similar reworks, shift root causes left into deterministic types, guards, or negative regression tests with red-then-green proof and prose cleanup. Fallback: cat ~/.agents/skills/nw-harden/SKILL.md"
---

# nw-harden · Rework Hardening & Prose Pruning

## Core Principle

**Prose reminders are liabilities; automated red-light guards are assets.** Before writing a rule, pass the counterfactual test: *"Without this, would the next engineer reading current code and tests hit the same trap?"* If a trap was already documented in notes yet recurred, prose failed — upgrade it to a Layer 1–4 deterministic guard and delete the obsolete note after turning green.

## 1. Target Structural Root Causes (Never Hardcode Single-Case Patches)

Extract mechanism-level root causes from:
- High-risk mistakes caught in the current session or review (**harden on 1st occurrence**);
- Repeated `fix:` commits (`git log -n 40 --oneline`), `docs/error-log.md`, or cross-session agent/tool failures (`≥ 2` occurrences — extract real failing inputs into minimal replayable evals).

## 2. Shift Left Across 4 Deterministic Layers

1. **Types / Enums / Single Source of Truth (SSOT) & Differential Golden Contracts**: Eliminate duplicated formulas, thresholds, and magic strings; share one `cases.json -> golden.jsonl` contract across cross-language or dual-end implementations so drift fails at test time.
2. **Static Repository Guards (`repo_guard.py` + `pre-commit`)**: AST/regex checks blocking cross-file drift, test pollution of production paths, banned APIs, broken links, and obsolete wording.
3. **Artifact & Cross-Table Conservation Checks**: Enforce non-empty required columns, mutually exclusive business states, zero DOM placeholders, and data-driven golden tables (JSON/CSV + parametrized tests) so future bad cases add 1 data row instead of custom code.
4. **Negative Regression Tests**: Feed the actual historical failing sample and assert the guard or check **must fail**.
5. **Judgment Rules (Fallback Only)**: Put non-automatable judgment guidelines in review/taste docs (`≤ 1` page `TASTE.md` paired with binary golden evals) instead of bloating standing `AGENTS.md`.

## 3. Mandatory Red-Then-Green Proof (Smoke Alarm Law)

A check you have never seen fail is not proven:
- **Red proof**: Run the new guard/test against the **real failing sample or pre-fix state** (temporarily revert or load the pre-fix code in isolation) and observe it catch the bug and fail.
- **Green proof**: Run against the fixed codebase/artifacts and confirm `0 error` with zero false positives.

## 4. Prune Prose, Archive Old Drafts & Distill Reusable Assets

1. **Delete redundant prose**: Remove verbal reminders in `AGENTS.md` / `SKILL.md` now enforced by automated checks (leave only a 1-line pointer to the guard).
2. **Overwrite in-place**: Update the live spec in-place and delete superseded clauses. Append a 1-line history entry **only** if the repo already maintains a `DECISIONS.md` or changelog — never auto-create new history logs.
3. **Archive superseded plans safely**: Move replaced plan drafts to `docs/archive/`; **never** silently `rm` old files — list cleanup candidates for human confirmation.
4. **Distill validated workflows cleanly**: Embed stable steps in project-level `.agents/skills/<name>/SKILL.md` (zero cross-project token tax); keep volatile rules as pointers to their SSOT instead of copying prose.

## Gotchas

- Happy-path tests do not prevent regressions — without a negative assertion fed a real bad sample, hardening is incomplete.
- Never write "always-green" fake tests (mock-only self-loops, re-proving static types, or testing third-party frameworks).
- If the repo uses `.githooks/pre-commit`, verify `git config core.hooksPath` is active so hooks actually run.
