---
name: nw-plan
description: "Adversarial red-team plan critique (Mode A) or dual-model zero-draft blind planning (Mode B). Do not spawn subagents for casual discussion. Fallback: cat ~/.agents/skills/nw-plan/SKILL.md"
---

# nw-plan · Adversarial Plan Critique & Dual-Model Planning

## 1. Mode Selection

- **Mode A · Red-Team Critique (default when a draft or context exists)**:
  1. Ground a `v1` plan in actual source code, real data, specs, and project design principles/goals.
  2. Dispatch an **independent read-only critic** (different model/provider when available, fresh context) tasked with finding real failure modes, hidden assumptions, spec drift, and unnecessary complexity.
  3. Verify every critic finding against actual code/data before synthesizing `v2`.
- **Mode B · Dual-Model Blind Planning (when direction is unsettled)**:
  1. Draft your own plan in parallel while sending **only** the raw user requirement, relevant file paths, and hard constraints to an independent model (**never pass your draft or bias**).
  2. Compare the independently proposed approaches and reconcile trade-offs with concrete evidence.

## 2. Independent Critic Selection & Budgets

- Choose a model distinct from the lead agent (prefer a different provider). Default to **medium** reasoning effort for routine plans; escalate to **high** only for cross-table/financial/core-architecture decisions.
- **Strict read-only & isolated blind review**:
  - Critic must NOT edit files, write databases, run mutating scripts, or spawn nested subagents.
  - Strip the lead agent's self-evaluation and instruct the critic **not** to read historical memory files so it cannot anchor on prior preferences.
  - Bound critique to `≤ 25` tool calls and `≤ 150` lines; every finding must include `[measured]`/`[inferred]` and `file:line` evidence.

## 3. Reconciliation & Decision Aids

1. Re-verify every critic claim against real code and data. Present four sections: **Consensus / Adopted Fixes (with proof) / Rejected False Positives / Final Recommendation**.
2. When choosing between 2–4 UI layouts, schemas, or threshold tiers, generate a self-contained single-file interactive HTML comparison card if your host supports previewing it.
3. Planning alone does not authorize high-risk external actions (spending credits, writing production tables, publishing externally, irreversible deletes, or relaxing guardrails).

## Gotchas

- Never pass the lead agent's draft in Mode B — anchoring defeats blind dual-model planning.
- Reject vague stylistic nitpicks; only adopt findings backed by concrete failure paths or spec violations.
- Never blindly accept critic findings without checking the actual codebase first.
