---
name: project-goals
description: "Define or calibrate a project's north-star metric and per-subsystem goals (answers 'how good is good enough?'), measure today's baseline, and lock anti-regression guardrails. Fallback: cat ~/.agents/skills/project-goals/SKILL.md"
---

# project-goals · Measurable Goals & Anti-Regression Guardrails

> *Independent original implementation inspired by [@poteto's 3-skill decision methodology](https://x.com/poteto/status/2137630422595231887).*

## Scope & Permission Boundary

Stay strictly within the active project and subsystem. Read applicable `AGENTS.md`, existing goal docs, and verification scripts first. Default doc path is `docs/project-goals.md`. In consultation mode, present a draft only; write to project docs only with explicit approval, and separate confirmed thresholds, measured baselines, and candidate proposals.

## Core Role: Turn Vague Wishes into Self-Verifiable Loops

Answers **"how good is good enough?"**:
- **Vague ask** (*"make onboarding smoother"*) → agents guess, forcing humans into endless review rounds.
- **Quantified goal** (*"onboarding completes in `≤ 60s` with error rate non-regressing"*) → agents can autonomously run **try → measure → iterate** within safe boundaries and hand back only when the bar is met.

## Building & Measuring the Goal Tree

1. **1 North-Star Metric + 1 Core Metric per Subsystem**:
   - Lock **1** overall outcome metric (`Today -> Goal`) proving the project works, plus **1** supporting metric per critical subsystem. State target users and explicit non-goals; reject vanity metrics nobody checks.
   - Pair every core metric with **non-regression guardrails** so local subsystem speedups cannot degrade overall quality.
2. **Measure Today Immediately**:
   - Use one consistent ledger table (mark unconfirmed target thresholds as `candidate`):

| Level (Project / Subsystem) | Metric Definition, Denominator & Exclusions | Sample & Window | Today Baseline & Source | Target (Goal) | Non-Regression Guardrail | Re-test Command & Evidence |
|---|---|---|---|---|---|---|

   - Whenever logs, test suites, benchmarks, or read-only stats are accessible, **run the measurement command now** and record the real `Today` baseline. Never claim improvement without a baseline.
3. **Anti-Gaming Check**:
   - Verify the metric cannot be gamed by skipping hard samples, double-counting, shrinking the window, or reporting success latency while hiding failure rate. Mark zero-denominator cases as non-evaluable.
4. **Honest Verification & Updates**:
   - Separate executed measurements from planned checks. Hard guardrail failures cannot be averaged away by other gains. Update `docs/project-goals.md` whenever thresholds or guardrails are recalibrated.

## Gotchas

- Never invent or estimate `Today` numbers — mark `unmeasured` with a minimal collection command if no data source is accessible.
- Setting goals never expands external execution authority (spending credits, writing production tables, publishing, or deleting data).
