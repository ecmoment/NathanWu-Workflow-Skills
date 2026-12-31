#!/usr/bin/env python3
"""Whitelist sync, clean-dir install test, and LOCAL-ONLY atomic commit tool for nathanwuworkflowskills.

Hard safety guarantees:
- Read-only against upstream ~/.agents/skills (never modifies or deletes local originals or symlinks).
- Exports ONLY whitelisted pure scripts declared in manifest.json and tracks SHA-256 drift for prose skills.
- Runs verify_public.py --self-test AND a clean-directory install/uninstall test before committing.
- Creates LOCAL-ONLY git commits on whitelisted public paths; NEVER invokes `git push`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_UPSTREAM = Path.home() / ".agents" / "skills"
SYNC_STATE_FILE = REPO_ROOT / ".sync-state.json"

ALLOWED_COMMIT_PREFIXES = (
    "skills/nw-",
    "skills/design-principles/",
    "skills/project-goals/",
    "skills/empirical-research/",
    "tools/",
)
ALLOWED_COMMIT_FILES = frozenset({
    ".gitignore",
    ".sync-state.json",
    "CHANGELOG.md",
    "LICENSE",
    "README.md",
    "README.zh-CN.md",
    "VERSION",
    "install.sh",
    "manifest.json",
    "uninstall.sh",
})


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_manifest(root: Path) -> dict:
    return json.loads((root / "manifest.json").read_text(encoding="utf-8"))


def load_sync_state(root: Path) -> dict:
    p = root / ".sync-state.json"
    if not p.is_file():
        return {"upstream_sha256": {}}
    return json.loads(p.read_text(encoding="utf-8"))


def save_sync_state(root: Path, state: dict) -> None:
    (root / ".sync-state.json").write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def is_whitelisted_public_path(rel_path: str) -> bool:
    norm = rel_path.replace("\\", "/")
    if norm in ALLOWED_COMMIT_FILES:
        return True
    return any(norm.startswith(prefix) for prefix in ALLOWED_COMMIT_PREFIXES)


def check_drift(root: Path, upstream: Path) -> dict:
    manifest = load_manifest(root)
    state = load_sync_state(root).get("upstream_sha256", {})
    drifted_scripts: list[str] = []
    drifted_prose: list[str] = []
    missing_upstream: list[str] = []

    for item in manifest.get("auto_export_scripts", []):
        rel = item["upstream_rel"]
        src = upstream / rel
        if not src.is_file():
            missing_upstream.append(rel)
            continue
        cur = sha256_file(src)
        if state.get(rel) != cur or not (root / item["public_rel"]).is_file():
            drifted_scripts.append(rel)

    for rel in manifest.get("tracked_prose_sources", []):
        src = upstream / rel
        if not src.is_file():
            missing_upstream.append(rel)
            continue
        cur = sha256_file(src)
        if state.get(rel) != cur:
            drifted_prose.append(rel)

    return {
        "drifted_scripts": drifted_scripts,
        "drifted_prose": drifted_prose,
        "missing_upstream": missing_upstream,
    }


def apply_script_exports(root: Path, upstream: Path, mark_prose_synced: bool = False) -> list[str]:
    manifest = load_manifest(root)
    state = load_sync_state(root)
    hashes = state.setdefault("upstream_sha256", {})
    exported: list[str] = []

    for item in manifest.get("auto_export_scripts", []):
        src = upstream / item["upstream_rel"]
        if not src.is_file():
            raise FileNotFoundError(f"Upstream whitelisted script missing: {src}")
        text = src.read_text(encoding="utf-8")
        for old, new in item.get("sanitize_replacements", []):
            text = text.replace(old, new)
        for pat, repl in item.get("sanitize_regex_replacements", []):
            text = re.sub(pat, repl, text)
        dst = root / item["public_rel"]
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(text, encoding="utf-8")
        if src.stat().st_mode & 0o111:
            dst.chmod(0o755)
        hashes[item["upstream_rel"]] = sha256_file(src)
        exported.append(item["public_rel"])

    if mark_prose_synced:
        for rel in manifest.get("tracked_prose_sources", []):
            src = upstream / rel
            if src.is_file():
                hashes[rel] = sha256_file(src)

    save_sync_state(root, state)
    return exported


def test_clean_install(root: Path) -> None:
    """Verify install.sh and uninstall.sh safety in isolated temp directories (including same-name & edit protection)."""
    with tempfile.TemporaryDirectory() as td:
        # 1. Source-overlap guard: uninstall.sh & install.sh must refuse to target repo's own skills/ directory
        for script_name in ("install.sh", "uninstall.sh"):
            overlap = subprocess.run(
                ["bash", str(root / script_name), "--dry-run", "--dir", str(root / "skills"), "--only", "ext"],
                capture_output=True,
                text=True,
                check=False,
            )
            if overlap.returncode == 0:
                raise RuntimeError(f"{script_name} failed to block source-directory overlap!")

        # 2. Same-name unmanaged skill protection
        conflict_dir = Path(td) / "conflict_skills"
        foreign_nw = conflict_dir / "nw-loop"
        foreign_nw.mkdir(parents=True)
        (foreign_nw / "SKILL.md").write_text("user custom nw-loop\n", encoding="utf-8")
        ins_conflict = subprocess.run(
            ["bash", str(root / "install.sh"), "--dir", str(conflict_dir), "--copy", "--only", "nw"],
            capture_output=True,
            text=True,
            check=False,
        )
        if ins_conflict.returncode == 0 or (foreign_nw / "SKILL.md").read_text(encoding="utf-8") != "user custom nw-loop\n":
            raise RuntimeError("install.sh overwrote unmanaged same-name skill!")
        subprocess.run(["bash", str(root / "uninstall.sh"), "--dir", str(conflict_dir), "--only", "nw"], check=True)
        if not (foreign_nw / "SKILL.md").is_file():
            raise RuntimeError("uninstall.sh deleted unmanaged same-name skill!")

        # 3. Normal --copy & --symlink install, locally-edited copy protection, and clean uninstall
        for mode_flag in ("--copy", "--symlink"):
            target = Path(td) / f"skills_{mode_flag.lstrip('-')}"
            sentinel = target / "third-party-keep" / "SKILL.md"
            sentinel.parent.mkdir(parents=True)
            sentinel.write_text("keep me untouched\n", encoding="utf-8")

            subprocess.run(["bash", str(root / "install.sh"), "--dir", str(target), mode_flag], check=True)
            manifest = load_manifest(root)
            expected_names = sorted(manifest.get("public_skills", []))
            installed = sorted(p.name for p in target.iterdir() if p.is_dir() and p.name != "third-party-keep" and (p / "SKILL.md").is_file())
            if installed != expected_names:
                raise RuntimeError(f"Expected {len(expected_names)} installed skills ({mode_flag}), got {installed}")
            if not sentinel.is_file() or sentinel.read_text(encoding="utf-8") != "keep me untouched\n":
                raise RuntimeError("install.sh modified non-package skill!")

            # Verify bundled scripts run cleanly from installed clean directory
            chk = target / "nw-verify" / "scripts" / "check_repeat_fix_harden.py"
            subprocess.run([sys.executable, str(chk), "--self-test"], check=True)
            tr = target / "nw-handoff" / "scripts" / "thread_runs.py"
            subprocess.run([sys.executable, str(tr), "--self-test"], check=True)

            if mode_flag == "--copy":
                # 1) Locally edited SKILL.md must be blocked on reinstall AND preserved on uninstall
                edited = target / "nw-loop" / "SKILL.md"
                edited.write_text(edited.read_text(encoding="utf-8") + "\n# local edit\n", encoding="utf-8")
                reins_md = subprocess.run(
                    ["bash", str(root / "install.sh"), "--dir", str(target), "--copy", "--only", "nw"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if reins_md.returncode == 0 or "# local edit" not in edited.read_text(encoding="utf-8"):
                    raise RuntimeError("install.sh overwrote locally modified SKILL.md without --force!")

                # 2) Locally edited bundled script AND extra user file must be blocked on reinstall AND preserved on uninstall
                edited_script = target / "nw-verify" / "scripts" / "check_repeat_fix_harden.py"
                edited_script.write_text(edited_script.read_text(encoding="utf-8") + "\n# user script tweak\n", encoding="utf-8")
                extra_user_file = target / "nw-plan" / "custom_notes.md"
                extra_user_file.write_text("my local notes\n", encoding="utf-8")
                reins_sc = subprocess.run(
                    ["bash", str(root / "install.sh"), "--dir", str(target), "--copy", "--only", "nw"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if reins_sc.returncode == 0 or "# user script tweak" not in edited_script.read_text(encoding="utf-8"):
                    raise RuntimeError("install.sh overwrote locally modified bundled script without --force!")

                subprocess.run(["bash", str(root / "uninstall.sh"), "--dir", str(target)], check=True)
                if not edited.is_file() or not edited_script.is_file() or not extra_user_file.is_file():
                    raise RuntimeError("uninstall.sh deleted locally modified SKILL.md, bundled script, or extra user file without --force!")
                subprocess.run(["bash", str(root / "uninstall.sh"), "--dir", str(target), "--force"], check=True)
            else:
                # Symlink mode idempotent reinstall must succeed cleanly
                subprocess.run(["bash", str(root / "install.sh"), "--dir", str(target), "--symlink"], check=True)
                subprocess.run(["bash", str(root / "uninstall.sh"), "--dir", str(target)], check=True)

            remaining = [p.name for p in target.iterdir() if p.name != "third-party-keep"]
            if remaining:
                raise RuntimeError(f"uninstall.sh left skill entries behind: {remaining}")
            if not sentinel.is_file():
                raise RuntimeError("uninstall.sh deleted non-package skill!")

    print("[OK] Clean-directory install/uninstall smoke test passed (--copy & --symlink, all 16 skills, overlap/same-name/local-edit protections verified).")


def local_atomic_commit(root: Path, message: str | None) -> int:
    # 1. Mandatory public validator + privacy/leak gate
    subprocess.run([sys.executable, str(root / "tools" / "verify_public.py"), "--self-test", "--root", str(root)], check=True)
    # 2. Mandatory clean-directory install/uninstall verification
    test_clean_install(root)

    # 3. Inspect changed/untracked paths and enforce strict public whitelist
    st = subprocess.run(["git", "-C", str(root), "status", "--porcelain"], capture_output=True, text=True, check=True)
    candidates: list[str] = []
    rejected: list[str] = []
    for raw_line in st.stdout.splitlines():
        if not raw_line.strip():
            continue
        rel = raw_line[3:].strip()
        if " -> " in rel:
            rel = rel.split(" -> ", 1)[1].strip()
        rel = rel.strip('"')
        # Expand untracked directories via git ls-files --others --exclude-standard
        p = root / rel
        if p.is_dir():
            sub = subprocess.run(
                ["git", "-C", str(root), "ls-files", "--others", "--exclude-standard", rel],
                capture_output=True,
                text=True,
                check=True,
            )
            paths = [ln.strip() for ln in sub.stdout.splitlines() if ln.strip()]
        else:
            paths = [rel]
        for path_item in paths:
            if is_whitelisted_public_path(path_item):
                candidates.append(path_item)
            else:
                rejected.append(path_item)

    if rejected:
        print(f"[ERROR] Refusing to commit non-whitelisted paths: {rejected}", file=sys.stderr)
        return 1
    if not candidates:
        print("[OK] No whitelisted public changes to commit.")
        return 0

    candidates = sorted(set(candidates))
    subprocess.run(["git", "-C", str(root), "add", "--", *candidates], check=True)
    commit_msg = message or f"chore(sync): update {len(candidates)} whitelisted public file(s)"
    subprocess.run(["git", "-C", str(root), "commit", "-m", commit_msg], check=True)
    sha = subprocess.check_output(["git", "-C", str(root), "rev-parse", "--short", "HEAD"], text=True).strip()
    print(f"[OK] Local-only atomic commit created: {sha} ({len(candidates)} whitelisted files). Not pushed to any remote.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Whitelist sync & local-only atomic commit helper for nathanwuworkflowskills.")
    ap.add_argument("--upstream", type=Path, default=DEFAULT_UPSTREAM)
    ap.add_argument("--check", action="store_true", help="Detect upstream nw-* SHA-256 drift")
    ap.add_argument("--apply", action="store_true", help="Auto-export & sanitize whitelisted pure scripts from upstream")
    ap.add_argument("--mark-prose-synced", action="store_true", help="Record current upstream prose SKILL.md hashes as synced")
    ap.add_argument("--test-install", action="store_true", help="Run clean-directory install/uninstall smoke test")
    ap.add_argument("--commit", action="store_true", help="Verify + clean-install test + create LOCAL-ONLY atomic commit (never pushes)")
    ap.add_argument("--message", type=str, default=None)
    args = ap.parse_args()

    if not any((args.check, args.apply, args.test_install, args.commit)):
        ap.print_help()
        return 0

    if args.apply:
        exported = apply_script_exports(REPO_ROOT, args.upstream.resolve(), mark_prose_synced=args.mark_prose_synced)
        print(f"[OK] Exported {len(exported)} whitelisted script(s): {', '.join(exported)}")

    if args.check:
        drift = check_drift(REPO_ROOT, args.upstream.resolve())
        print(json.dumps(drift, indent=2, ensure_ascii=False))

    if args.test_install:
        test_clean_install(REPO_ROOT)

    if args.commit:
        return local_atomic_commit(REPO_ROOT, args.message)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
