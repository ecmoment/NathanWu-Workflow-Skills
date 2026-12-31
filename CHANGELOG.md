# Changelog

All notable public releases of **NathanWuWorkflowSkills (Nathan Wu Workflow Skills)** are documented here.
This project follows [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-31

### Added
- Initial public release of the **16-skill AI engineering workflow suite** (preserving all original skill identifiers):
  - **13 Core `nw-*` Engineering Workflow Skills**:
    - Planning & alignment: `nw-subtask`, `nw-plan`
    - Execution & parallelization: `nw-loop`, `nw-parallel`, `nw-batch`, `nw-team` (with `references/dispatch.md`)
    - Verification, review & hardening: `nw-verify` (with `scripts/check_repeat_fix_harden.py`), `nw-review`, `nw-harden`
    - Knowledge, handoff & optimization: `nw-sync-md`, `nw-handoff` (with `scripts/thread_runs.py`), `nw-retro` (with `scripts/context_prune_audit.py`), `nw-hunt`
  - **3 Poteto-Inspired Decision Extension Skills** (independent original implementations crediting [@poteto](https://x.com/poteto/status/2137630422595231887)):
    - `design-principles`, `project-goals`, `empirical-research`
- Cross-runtime installer (`install.sh`) and clean uninstaller (`uninstall.sh`) supporting Codex, Claude Code, Gemini/Antigravity, `~/.agents/skills`, or any custom directory (`--only all|nw|ext`, `--copy` or `--symlink`).
- Public verification & zero-leak privacy gate (`tools/verify_public.py`) and local-only whitelist sync helper (`tools/sync_public.py`, never auto-pushes).
- Full English (`README.md`) and Simplified Chinese (`README.zh-CN.md`) documentation under MIT License (for original authored files).
