---
name: empirical-research
description: "Evaluate new asks via a 3-gate funnel (fits principles -> moves core numbers -> tiny measured spike) outputting SHIP/REJECT/SPIKE MORE, plus 5-decision blind calibration. Fallback: cat ~/.agents/skills/empirical-research/SKILL.md"
---

# empirical-research · Empirical 3-Gate Funnel & Blind Calibration

> *Independent original implementation inspired by [@poteto's 3-skill decision methodology](https://x.com/poteto/status/2137630422595231887).*

## Scope & Permission Boundary

Stay strictly within the active project. Read applicable `AGENTS.md`, `docs/design-principles.md`, and `docs/project-goals.md` (if present). Read-only research must never write formal production data, spend paid credits, or publish externally.

## Mode 1: 3-Gate Empirical Funnel (Answers "Should We Build This?")

Run every new idea, feature request, or tool proposal sequentially through 3 gates:

1. **Gate 1 — Fits a principle?**
   - Check existing capabilities, `design-principles`, and hard constraints. If already covered or in direct violation of core principles/constraints, return **`REJECT`** immediately with exact evidence — do not build a prototype.
2. **Gate 2 — Moves the numbers?**
   - Name which north-star or subsystem metric in `project-goals` this moves. Reject or downgrade proposals with no material impact unless they are required safety guardrails.
   - **Pre-register criteria before seeing results**: lock falsifiable hypothesis, baseline, success threshold, falsification condition, and stop condition upfront — never cherry-pick favorable metrics afterward.
3. **Gate 3 — Build a tiny version & measure**
   - Verify primary sources (record URL, version, date, and assumptions). Run an **offline replay, small-sample comparison, or isolated tiny spike** on the exact same sample set (including failure and edge cases) against the baseline.
   - Report sample size, raw counts, deltas (distinguishing **percentage points** from **relative change**), maintenance cost, confounders, and repro steps. Strictly separate measured, cited, simulated, and inferred claims.
4. **Verdict First & Feedback Loop**:
   - Open with **`SHIP`** (evidence meets bar & guardrails intact; does not auto-authorize live rollout), **`REJECT`** (falsified or complexity exceeds gain), or **`SPIKE MORE`** (state the single missing measurement that flips the decision).
   - Feed newly discovered boundaries or counter-examples back as proposed updates to `docs/design-principles.md` and `docs/project-goals.md`.

## Mode 2: 5-Decision Blind Calibration

When testing whether `design-principles.md` and `project-goals.md` accurately capture maintainer judgment:
1. Extract and sanitize **5** historical decisions with clear settled outcomes (strip outcomes and post-hoc code clues; keep context, constraints, and options).
2. Dispatch **1 fresh read-only subagent** (`medium` effort) given **only** the 5 prompts + `design-principles.md` + `project-goals.md`, explicitly forbidden from reading current source code, `git log`, or memory files.
3. Compare blind answers and reasoning against actual historical choices; patch missing, overbroad, or conflicting principles/metrics for every miss.

## Gotchas

- Never peek at post-hoc outcomes during blind calibration.
- Even after 5/5 blind calibration passes, the **5 high-risk boundaries** (money/credits, formal shared tables, external publish/messages, irreversible delete, relaxing core guardrails) always keep explicit human approval and independent review.
