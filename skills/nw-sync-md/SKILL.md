---
name: nw-sync-md
description: "Update the single source of truth when the user explicitly asks to remember a long-term rule or sync docs. Never trigger on one-off instructions. Fallback: cat ~/.agents/skills/nw-sync-md/SKILL.md"
---

# nw-sync-md · Long-Term Rule Sync & SSOT Maintenance

Sync only explicit long-term requirements into the single authoritative rule document. Inspect real entry points and uncommitted edits before changing anything.

## 1. Locate the Single Source of Truth (Never Create Parallel Docs)

Search in order and stop at the first match; every rule has **one** authoritative home, and other docs/skills only hold a pointer to it:
1. The rule/requirements index inside repo root `AGENTS.md`;
2. Existing authoritative spec/rule doc (e.g., `docs/REQUIREMENTS.md`, `docs/SPEC.md`);
3. If none exists, propose a location aligned with repo conventions and inform the user before creating a new file.

## 2. Check Existing Decisions & Ask Only Unsettled Conflicts

1. Read the SSOT, config, code, templates, and guards. If the user already specified the old rule, new rule, and scope, apply it directly without re-asking.
2. If an unresolved conflict, unclear scope, or permission change appears, list file, old wording, new requirement, and impact — never let contradicting rules coexist.
3. Offer a clear recommendation (replace, keep with narrow exception, or defer) with rationale.

## 3. In-Place Overwrite, Standalone Reader View & Shift Left

1. **Overwrite in-place & erase conversational traces**: Edit the target clause directly and delete replaced wording — never stack contradictory patches at the bottom. Write from a **first-time standalone reader's perspective**: keep the factual substance and strip chat-history phrasing (*"per latest discussion..."*, *"we no longer only do X"*).
2. **History logs only when already present**: Append 1 concise row **only** if the repo already maintains `DECISIONS.md` or a rule-change log; never auto-create new changelog files.
3. **Archive superseded drafts safely**: Move obsolete plan drafts to `docs/archive/`; never silently physically delete files — list candidates for confirmation.
4. **Automate deterministic rules**: Push deterministic constraints (naming, limits, bans, formats, paths) into types, linters, tests, or `repo_guard.py` via `nw-harden`, and delete the duplicated prose once enforced. Keep prose only for non-automatable context or judgment.

## 4. Rule Migration Protocol (Context Pruning)

When moving details out of root `AGENTS.md` into subdirectory `AGENTS.md` or `references/`: copy clauses **verbatim** first, verify the target loading scope, compress the root entry to goal + trigger + pointer (keep global hard redlines in root), and run a blind noun-level check via `nw-review` if `> 10` lines were removed.

## Gotchas

- Saying *"noted"* without updating the SSOT doc or automated guard counts as **incomplete**.
- Never write one-off session instructions (*"skip this file today"*) into long-term rule documents.
- Never overwrite or mix unrelated uncommitted edits in shared repositories.
