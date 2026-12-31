---
name: design-principles
description: "Extract durable project design principles from commit/PR trade-offs, or resolve architecture and product forks by principle (answers 'which option should we pick?'). Fallback: cat ~/.agents/skills/design-principles/SKILL.md"
---

# design-principles · Durable Decision Principles

> *Independent original implementation inspired by [@poteto's 3-skill decision methodology](https://x.com/poteto/status/2137630422595231887).*

## Scope & Permission Boundary

Stay strictly within the active project, subsystem, and tenant boundary. Read applicable `AGENTS.md`, existing decision logs, goals, and guardrails first. Default doc paths are `docs/design-principles.md` and `docs/project-goals.md` unless the repo already uses another location. In consultation mode, output a draft only; update project docs only with explicit approval, preserve human edits, and never widen execution permissions.

## Core Distinction: Principle vs Single-Point Rule

Answers **"when facing a fork, which option should we choose?"**:
- **Single-point rule** (e.g., *"don't touch this menu"*) answers **1** question. Hard safety redlines and deterministic bans belong in `AGENTS.md`, tests, or static guards — not here.
- **Design principle** (e.g., *"keep one obvious path per job"*) answers the **next 100** similar questions (e.g., rejecting an unnecessary "Advanced Settings" tab on sight).

## Mode 1: Induce Principles from History (Cold Start)

1. **Mine real Yes/No evidence**: Inspect recent commits (`git log -n 100`), reverts, fix history, PR trade-offs, and guard evolution to surface patterns the project repeatedly chose (Yes) or rejected (No). Do not promote accidental habits into principles.
2. **Converge on ~5 sharp principles**: Cut platitudes everyone agrees with (*"keep code clean"*, *"balance speed and quality"*) that cannot eliminate any real alternative.
3. **Required format**: State **"In conflict X → prioritize Y, accepting trade-off Z → exception W"**, backed by a **real commit SHA or file citation** and **1 falsifiable counter-example**.

## Mode 2: Arbitrate New Forks (Daily Decisions)

1. **Filter by hard constraints first, then compare competing values**: Eliminate options that violate safety redlines or guards, then name the two competing goods in tension (e.g., traceability over raw speed).
2. **Recommend clearly & stress-test boundaries**: Cite the applicable principle, state what is sacrificed, reversibility, and required approvals. Test the decision against 1 past case or extreme boundary to see when it flips; ask at most 5 questions (with recommended defaults) only when key ambiguity would change the outcome.

## Calibration

- Distill every human override into a proposed refinement for `docs/design-principles.md`; shift recurring deterministic mistakes (`≥ 2`) into tests/guards.
- Pair with `empirical-research`'s **5-Decision Blind Calibration** to test whether the written principles accurately reproduce the maintainer's judgment.

## Gotchas

- Never pad with generic engineering slogans that cannot reject a concrete alternative.
- A principle ruling never bypasses the 5 high-risk approval and independent-review boundaries.
