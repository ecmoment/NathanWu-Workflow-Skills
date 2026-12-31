# NathanWuWorkflowSkills (Nathan Wu Workflow Skills)

[English](README.md) | [简体中文](README.zh-CN.md)

**A battle-tested 16-skill AI engineering workflow suite** (**13 Core `nw-*` Workflow Skills** + **3 Poteto-Inspired Decision Extension Skills**) for **Codex**, **Claude Code**, **Gemini / Antigravity**, and **T3 Code** — built around first principles: deterministic guardrails over prose, real execution proof over mock green, isolated worktree parallelism, and strict high-risk safety gates.

> **Version**: `1.0.0` · **License**: [MIT](LICENSE) (applies to Nathan Wu's original authored files; see Attribution below)

---

## Why NathanWuWorkflowSkills?

Most AI coding setups break down in the same 5 ways:
1. **Prose bloat** — adding more instructions to `AGENTS.md` until the model ignores half of them.
2. **False green** — unit tests pass on mocks while the real page is blank or the real script fails.
3. **Endless review loops** — spawning 3–5 redundant review rounds on minor tweaks, burning tokens and wall-clock time.
4. **Shared-tree collisions** — parallel agents editing the same directory and clobbering each other's files.
5. **Context rot** — 40-turn threads drifting off-spec with no structured handoff.

**NathanWuWorkflowSkills** solves these with **13 core `nw-*` engineering skills**, **3 pre-build decision extensions**, and **3 zero-token deterministic Python scripts** (all original skill identifiers preserved).

---

## Part 1 — Core Suite: 13 `nw-*` Engineering Workflow Skills

| Stage | Skill | Purpose | Typical Prompt |
|---|---|---|---|
| **Plan** | `nw-subtask` | Clarify acceptance criteria (`≤ 5` frontier questions) and split into minimal verifiable steps | *"Use `nw-subtask` to align goals and split this feature into verifiable steps."* |
| **Plan** | `nw-plan` | Adversarial red-team plan critique (Mode A) or zero-draft dual-model blind planning (Mode B) | *"Run `nw-plan` to red-team this architecture before we write code."* |
| **Build** | `nw-loop` | Single-session end-to-end execution loop (Entry A) or first-principles repo health audit & fix (Entry B) | *"Execute the approved plan end-to-end with `nw-loop`."* |
| **Build** | `nw-parallel` | Isolated `git worktree` parallelism for 2–4 heterogeneous modules with explicit write scopes | *"Split these 3 modules with `nw-parallel` in isolated worktrees."* |
| **Build** | `nw-batch` | Flat wave-based batch engine for 5–20 independent mechanical units (1 approval, waves of 3–5) | *"Use `nw-batch` to migrate these 12 test files in waves."* |
| **Build** | `nw-team` | Heavy 5-role cross-model orchestration (Host / Blue / Red / Coder / Verifier) for L2/L3 high-risk work | *"Start `nw-team` (2-round review) for this high-risk billing migration."* |
| **Verify** | `nw-verify` | Real-runtime verification, read-after-write checks, non-empty DOM proof & repeat-fix detection | *"Run `nw-verify` to prove the fix with fresh runtime evidence."* |
| **Review** | `nw-review` | Isolated cross-model blind code review (Spec axis × Engineering axis, strict `1+1` round cap, no R3) | *"Run `nw-review` for an isolated cross-model diff audit."* |
| **Harden** | `nw-harden` | Shift root causes left into types/guards/negative regression tests with red-then-green proof & prose cleanup | *"Use `nw-harden` to turn this bug into a red-then-green guard and prune old prose."* |
| **Docs** | `nw-sync-md` | Update the single source of truth in-place, erase chat-steering traces, push deterministic rules to checks | *"Sync this long-term rule to our SSOT doc using `nw-sync-md`."* |
| **Handoff** | `nw-handoff` | In-thread `recap` when returning to a busy thread, or `≤ 60`-line pointer-only `create/resume` handoff | *"Use `nw-handoff create` to package a clean handoff for a fresh thread."* |
| **Evolve** | `nw-retro` | Cross-session workflow retrospective, context-budget pruning audit & friction-to-eval distillation | *"Run `nw-retro` to audit context size and workflow friction."* |
| **Optimize** | `nw-hunt` | 10x performance/cost hunting, AI slop & flaky-test removal (`No Number, No Theory` + Falsifier/Defender gate) | *"Use `nw-hunt` to find 10x latency wins and run a Falsifier check before coding."* |

---

## Part 2 — Decision Extensions: 3 Poteto-Inspired Skills

> **Inspiration & Provenance**: These 3 skills are **independent original implementations** authored by Nathan Wu, inspired by [@poteto's 3-skill decision methodology post](https://x.com/poteto/status/2137630422595231887). No third-party text or code is copied.

| Skill | Core Question Answered | Role in the Workflow |
|---|---|---|
| `design-principles` | *"Which option should we pick?"* | Mine ~5 durable project principles from commit/PR history (with evidence & counter-examples) or arbitrate architecture/product forks |
| `project-goals` | *"How good is good enough?"* | Define 1 north-star metric + 1 core metric per subsystem, measure today's baseline immediately, and lock anti-regression guardrails |
| `empirical-research` | *"Should we build this?"* | Evaluate new asks via a 3-gate funnel (`fits principles -> moves numbers -> tiny measured spike`) outputting `SHIP / REJECT / SPIKE MORE`, plus 5-decision blind calibration |

---

## Included Zero-Token Scripts

- `skills/nw-verify/scripts/check_repeat_fix_harden.py` — Detects files hit by `≥ 2` `fix:` commits without accompanying test/guard updates (`[HARDEN_DUE]`). Works in any Git repo.
- `skills/nw-handoff/scripts/thread_runs.py` — Optional read-only T3 Code SQLite probe for thread turn/item thresholds (`HANDOFF_DUE`) and machine-wide subagent concurrency (`WAVE_THROTTLE`). Gracefully prints `UNKNOWN` outside T3 Code.
- `skills/nw-retro/scripts/context_prune_audit.py` — Read-only context budget, shadowing (`CLAUDE.md`/`GEMINI.md`), and duplicate-rule auditor.

---

## Installation

Clone the repository and run `install.sh` (installs only the 16 skills from this repo; never touches your other skills):

```bash
git clone https://github.com/ecmoment/NathanWuWorkflowSkills.git
cd NathanWuWorkflowSkills

# Install all 16 skills (13 core nw-* + 3 decision extensions) into all runtimes:
./install.sh --target all

# Or install ONLY the 13 core nw-* skills:
./install.sh --target all --only nw

# Or pick a specific runtime:
./install.sh --target codex     # ~/.codex/skills
./install.sh --target claude    # ~/.claude/skills
./install.sh --target gemini    # ~/.gemini/config/skills
./install.sh --target agents    # ~/.agents/skills

# Or copy standalone files into a custom directory (great for CI or isolated testing):
./install.sh --dir /path/to/my-skills --copy
```

## Uninstallation

Removes **only** the skills installed by this repo from the selected target(s), leaving all other skills untouched:

```bash
./uninstall.sh --target all
# Or only remove the 13 nw-* skills:
./uninstall.sh --target all --only nw
# Or for a custom directory:
./uninstall.sh --dir /path/to/my-skills
```

---

## Built-in Safety Boundaries

All skills enforce five non-negotiable high-risk gates:
1. **Spending money / paid API credits**
2. **Writing formal / shared production tables or databases**
3. **External publishing / sending messages**
4. **Irreversible data deletion**
5. **Relaxing or bypassing core security / approval guardrails**

Any action touching these five categories stops in a safe staging state and requires an **independent read-only review + explicit human approval** before landing.

---

## Testing & Verification

Run the built-in public validator (checks all 16 skills, frontmatter, byte/line budgets, zero privacy/secret leaks, and runs all script self-tests):

```bash
python3 tools/verify_public.py --self-test
```

---

## License, Attribution & Maintainer Sync

- **License**: [MIT License](LICENSE) covering Nathan Wu's original authored files in this repository.
- **Attribution**: The 3 decision extension skills (`design-principles`, `project-goals`, `empirical-research`) are original implementations inspired by [@poteto](https://x.com/poteto/status/2137630422595231887).
- **Versioning & Sync**: Semantic Versioning (`VERSION` + `CHANGELOG.md`). Maintainers syncing from a local hub use `python3 tools/sync_public.py --check / --apply / --commit` (creates local-only atomic commits after full verification; never auto-pushes to public remotes).
