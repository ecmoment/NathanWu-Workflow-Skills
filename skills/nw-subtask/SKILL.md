---
name: nw-subtask
description: "Clarify acceptance criteria and split complex dependent work into minimal verifiable steps with clear owners. Skip for simple single-step tasks. Fallback: cat ~/.agents/skills/nw-subtask/SKILL.md"
---

# nw-subtask · Alignment & Outcome-Based Task Breakdown

Define verifiable acceptance criteria first, strip completed or out-of-scope work, and split remaining work into minimal steps where each step has **one owner, one deliverable, and one verifiable proof**.

## 1. Align Before Executing

1. **When to align**: For multi-step features or ambiguous goals, start with a brief alignment doc (`_review/briefs/<slug>.md` or project spec) before dispatching implementation. Skip the brief for single-step tasks under 30 minutes.
2. **Seven-section brief**:
   - **Goal**: Which measurable outcome or metric this serves (never mistake process for the goal).
   - **Done Criteria**: Binary pass/fail verification criteria.
   - **Out of Scope**: Explicitly excluded items.
   - **Known Facts**: Verified facts with `[measured]` / `[inferred]` tags and file/command citations.
   - **Decisions**: Timestamped user decisions (mark tentative assumptions explicitly).
   - **Open Questions (`≤ 5`)**: Only unsettled decisions with a recommended default, rationale, and downside if wrong.
   - **Step Draft**: Ordered steps with owners, deliverables, and proof.
3. **Read-first discipline**: Inspect existing docs, code, and data before asking. Never ask lookupable facts. Ask at most **5** high-leverage questions per round, each with a recommended option first.

## 2. Strip Completed Work & Type Each Step

1. **Split only remaining work**: Separate what is already implemented, designed, pending verification, or out of scope. Reuse existing rules, tests, and artifacts.
2. **One owner, one proof per step**: Never mix agent execution, human sign-off, and external actions in the same step:
   - **`[agent]`**: Machine-verifiable output (file, test exit code, command output). Ban vague verbs (*"optimize"*, *"improve"*, *"follow up"*). Mark `risk: high` whenever a step touches any of the **5 high-risk boundaries** (money/paid credits, formal/shared production data, external publish/messaging, irreversible deletion, or relaxing core guardrails).
   - **`[agent -> human]`**: Deliverable awaiting explicit human decision before downstream steps proceed.
   - **`[human]`**: Actions requiring human credentials, approvals, or external communication.
   - **`[external]`**: Work owned by another team or system, specifying the expected handback artifact.

## 3. Routing & Isolation

- **2–4 heterogeneous modules** with clear contracts → `nw-parallel` (isolated `git worktree`).
- **5–20 independent mechanical units** → `nw-batch` (wave-based worktree batching).
- **Single-session end-to-end execution** → `nw-loop`.
- **Heavy cross-module / high-risk L2–L3 work** → `nw-team`.
- **10x performance/cost hunting or AI slop cleanup** → `nw-hunt`.

## Gotchas

- Never start downstream execution while critical acceptance criteria or high-risk boundaries remain unsettled.
- A `git worktree` isolates files, not shared databases, external APIs, or production tables — serialize writes to shared external resources.
