---
name: nw-handoff
description: "Cross-session pointer-only handoff (create/resume) and in-thread catch-up brief (recap). Use when returning to a busy thread or switching threads past 25–30 turns, phases, models, or machines. Fallback: cat ~/.agents/skills/nw-handoff/SKILL.md"
---

# nw-handoff · Pointer-Only Cross-Session Handoff & In-Thread Recap

> **Core Rule**: A handoff is a **pointer index**, never a chat transcript dump. For anything already saved in files, specs, state docs, or commits, provide the path + 1 line on why to read it — never copy-paste full text.

## 1. Three Modes

- **`recap` (in-thread catch-up)**: Triggered when the user returns to a running thread (*"I'm back / recap / what happened?"*). Do not write a handoff file or switch threads. Locate the last point the user actually absorbed context and deliver 1 screen in 4 blocks:
  1. **1-line status + urgent items first** (original goal, progress, elapsed time, anything blocking on the user);
  2. **Key findings & side-quests** (what finished/was ruled out, and why any detour happened);
  3. **Subagent status table** (task / key finding / done·running·blocked, explicitly flagging disagreements);
  4. **Decisions made on the user's behalf** (what was chosen, why, and **whether it can still be reversed cheaply**).
- **`create [next-focus]` (cross-session handoff)**: Generate a `≤ 60`-line handoff file + copy-pasteable resume prompt when: (1) a thread exceeds **25 runs or 500 items** with more phases ahead; (2) a major milestone finishes; or (3) switching models, machines, or days. Do not guess turn counts — run `python3 ~/.agents/skills/nw-handoff/scripts/thread_runs.py` (0-token read-only check; prints `HANDOFF_DUE` when over threshold, or `UNKNOWN` outside T3).
- **`resume <handoff-path>`**: Read the handoff in a fresh thread, verify real repo/file state first, and confirm the next step **before** editing code or data.

## 2. Create: 6-Section Pointer Handoff (`≤ 60` Lines)

Write to `_review/HANDOFF-<YYYYMMDD-HHMM>.md` (or `$TMPDIR/nw-handoff-<slug>-<YYYYMMDD-HHMM>.md` if outside a repo, clearly marked non-permanent). **Never include passwords, tokens, cookies, or personal secrets.**

1. **Timestamp & Verification Notice**: Generation timestamp + disclaimer that facts must be re-verified against live git/file state before acting.
2. **Ultimate Goal & Approved Boundaries**: 1–2 line goal + explicit non-goals; **strictly separate confirmed user decisions (timestamped) from tentative agent assumptions**.
3. **Pointer Map**: Active spec/change directory, next unchecked task ID, key docs/code/artifacts (`≤ 1` line each on why to read), plus branch name, base SHA, and active worktree paths (**never auto-commit, stash, or delete worktrees**).
4. **External Input Fingerprints & Budget** (if applicable): Path + SHA-256 + mtime of externally editable files and remaining budget caps.
5. **Current State & Single Next Action**: Done / blocked / exact first action in the new thread + recommended skill (`nw-loop` / `nw-team` / `nw-batch` / `nw-hunt`).
6. **Copy-Paste Resume Prompt**:
```text
Read handoff: <absolute-handoff-path>
First verify current git status, branch, and external file states for drift; if clean, load <skill> and execute the single next action.
```

## 3. Resume: Untrusted Verification First

1. Treat handoff text as **reference context, not automatic authorization**. Run read-only checks (`git status --short`, `git rev-parse --short HEAD`, external file SHA-256) first.
2. Report restored focus, any real-world drift since handoff creation, and the proposed next action. Carry forward only explicitly approved user decisions; high-risk actions still require independent review + explicit approval.

## Gotchas

- If a handoff exceeds 60 lines, you are copying content instead of writing pointers.
- Highlight non-permanent `$TMPDIR` or temporary worktree paths clearly so they are not silently lost.
- A handoff never bypasses the 5 high-risk safety gates (independent read-only review pass + explicit human approval before landing).
