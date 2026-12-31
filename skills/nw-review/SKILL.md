---
name: nw-review
description: "Authorized cross-model read-only code review checking regressions, scope violations, and business loss. Strict 1+1 round cap (no R3). Technical review does not replace high-risk sign-off. Fallback: cat ~/.agents/skills/nw-review/SKILL.md"
---

# nw-review · Isolated Cross-Model Read-Only Code Review

## Scope Boundary

Use when independent review is explicitly requested or required by project policy. Routine small fixes, pure copy edits, frontend UI/styling/theme tweaks, local branch merges, local container/test rebuilds, `--stage`/`dry-run` runs, and 10-second `git revert`-able local edits with zero high-risk side effects deliver directly after `nw-verify` — **do not auto-spawn cross-model reviews when unasked**. Any change touching the **5 high-risk boundaries** requires a fresh-context cross-model independent read-only review before landing.

## 1. Independent Reviewer Selection

Choose a model distinct from the implementer (prefer a different provider). Default to `medium` effort for routine diff reviews; escalate to `high` only for heavy architecture changes or 5-high-risk independent sign-offs. Never silently swap a user-requested model if unavailable — report instead.

## 2. Isolated Blind-Review Packet

Run `nw-verify` first on implementation tasks, then dispatch a read-only reviewer in a **fresh context**:
- **Strict read-only & anti-anchoring**: Reviewer must NOT modify files, write databases, run mutating scripts, or spawn subagents. Strip the lead agent's self-evaluation and instruct the reviewer **not** to read historical memory files. Cap at `≤ 25` tool calls and `≤ 120` lines. For worktree or unpushed changes, attach the complete `git diff --binary` patch.
- **Dual-Axis Report (never merge into one list)**:
  1. **Spec / Business Axis**: missed requirements, unasked scope creep, distorted business definitions.
  2. **Engineering / Redline Axis**: wrong calculations, data loss, unsafe writes, permission gaps, concurrency/state bugs, regressions, or guardrail violations. No style nitpicks.
- **Blocking Criteria**: Block only on concrete spec/redline violations with `file:line`, **trigger path/input**, and minimal fix. Mark `PASS` only when required checks have evidence and zero blockers; mark `PARTIAL` if evidence is incomplete.
- **Changes Can't Modify Their Own Checks**: If `.agents/REVIEW.md` (or `REVIEW.md`) exists, read rules from `git show HEAD:.agents/REVIEW.md`. Flag any diff that weakens tests, guards, or review checklists.

## 3. Verification & Hard `1+1` Round Cap (No Spontaneous R3)

1. Verify every reviewer finding against actual code/data; fix valid issues and re-run `nw-verify`, rebut false positives with code evidence, and escalate genuine trade-offs to the user.
2. **Hard `1+1` round cap (never launch R3)**: Routine reviews finish in 1 round. Only if R1 finds P0 blockers and they are fixed, open **1** fresh `-r2` reviewer strictly to verify the fix diff. P1/minor items and any small residual fixes after R2 are self-verified by the lead via guards/tests; if unresolved P0 disagreements remain after R2, escalate with evidence to the user — **never spontaneously dispatch R3 (round 3+)**.

## Rule-Pruning Blind Audit

When deleting `> 10` lines from rules or skills, dispatch a fresh cross-model read-only reviewer with **only** the deleted lines and current files (no rationale, no history, no memories) to verify every non-guessable constraint, number, and exception still has an active home.

## Gotchas

- Never reuse the implementer's session as its own independent reviewer.
- A passing review never grants authorization for external actions (spending credits, publishing, writing formal tables, or deleting data).
