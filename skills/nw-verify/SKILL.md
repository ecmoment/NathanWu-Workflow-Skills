---
name: nw-verify
description: "Run real-runtime verification before delivery: guards, tests, read-after-write proofs, non-empty UI checks, number attribution, and data isolation. Fallback: cat ~/.agents/skills/nw-verify/SKILL.md"
---

# nw-verify · Pre-Delivery Runtime Verification

## Core Iron Law

**Never claim "fixed / passed / working" without fresh command output and real exit codes from the current turn.** Passing mock unit tests does not prove the final artifact works.

## 1. Three-Tier Verification Discovery

1. **Project-specific verify skill**: If `.agents/skills/*-verify/SKILL.md` exists, run its exact checklist first.
2. **Repository deterministic guards**: Run `.githooks/pre-commit`, `tools/repo_guard.py` / `scripts/repo_guard.py`, or artifact linters (schema/spreadsheet/readonly audits) after checking for side effects.
3. **Rule SSOT**: Check repo `AGENTS.md` and relevant spec docs for required checks.

## 2. Five-Point Verification Proof (Explain Skipped Items in 1 Line)

1. **Deterministic guards `0 error`**: If the baseline is already red, diagnose and attach failure evidence — never wave it off as *"pre-existing / unrelated"*.
2. **Affected tests + negative regressions + repeat-fix probe**: Run full offline tests on shared entry points. Before committing bug fixes, run `python3 ~/.agents/skills/nw-verify/scripts/check_repeat_fix_harden.py --repo .` — on `[HARDEN_DUE]`, route to `nw-harden` to add a negative regression test or guard. Never weaken assertions or skip tests to go green.
3. **Real runtime / read-after-write proof**:
   - Files, spreadsheets, databases, or drafts: **read back after writing** to verify actual fields, row counts, headers, SHA-256, or rendered output. Stage or test on `≤ 10` samples first for batch jobs.
   - Web dashboards & services: verify real HTTP responses AND rendered DOM — **never stop at `HTTP 200` or offline mocks**; assert core data containers and key fields render non-empty with zero 404 assets.
4. **Explain the Number & `fail-closed` reality check**: Whenever thresholds, filters, pricing/profit formulas, or scoring change, report **before vs after counts/amounts/distributions and why they moved**. Financial, inventory, or outbound engines default to `fail-closed` on missing evidence.
5. **Isolation, Paired Cleanup, Doc Sync & Standalone Reader Check**: Verify `git status --short` shows zero pollution of protected source files or runtime directories; confirm temporary processes, ports, or test worktrees are closed (paired cleanup receipt); confirm standalone docs/reports contain zero conversational steering traces (*"as requested just now..."*).
6. **Long-Thread Handoff Probe**: Run `python3 ~/.agents/skills/nw-handoff/scripts/thread_runs.py` before closing; on `HANDOFF_DUE`, run `nw-handoff create` and append the resume prompt.

## 3. Concise Closing Format

- **Guards**: `<command> -> 0 error`
- **Tests**: `<command (exit 0)> -> X passed`
- **Runtime Proof & Numbers**: `<read-after-write / before -> after metric delta & attribution>`
- **Isolation & Docs**: `<zero pollution + spec sync + cleanup receipt>`

## Gotchas

- **Watch out for piped exit codes**: `pytest ... | tail` masks failures behind `tail`'s exit `0` — always use `set -o pipefail` or capture the test command's direct exit code.
- **No answer-peeking in offline evals**: Build evaluation inputs from real upstream production outputs, never hand-crafted against the target answer.
- Reversible local changes with zero high-risk side effects deliver directly once `nw-verify` passes; high-risk landings still require independent read-only review + human approval.
