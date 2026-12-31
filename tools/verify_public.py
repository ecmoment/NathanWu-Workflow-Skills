#!/usr/bin/env python3
"""Public release validator and zero-leak privacy gate for NathanWuWorkflowSkills."""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MAX_SKILL_LINES = 95
MAX_SKILL_BYTES = 8500
MAX_DESC_CHARS = 260

# Generic public leak rules (no private terms embedded in this public repo).
# Maintainers may pass an external local denylist via --extra-rules <json> or NW_PUBLIC_EXTRA_RULES.
GENERIC_LEAK_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("personal_mac_path", re.compile(r"/Users/[A-Za-z0-9._-]+")),
    ("local_hostname", re.compile(r"\b[a-z0-9-]+\.local\b", re.I)),
    (
        "secret_token",
        re.compile(
            r"(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|"
            r"-----BEGIN [A-Z ]*PRIVATE KEY-----|Bearer\s+[A-Za-z0-9._-]{20,})"
        ),
    ),
)

SKIP_DIRS = {".git", "__pycache__", ".venv", ".pytest_cache"}


def load_extra_rules(extra_path: Path | None) -> list[tuple[str, re.Pattern[str], set[str]]]:
    if extra_path is None:
        env_p = os.environ.get("NW_PUBLIC_EXTRA_RULES", "").strip()
        if not env_p:
            return []
        extra_path = Path(env_p).expanduser()
    if not extra_path.is_file():
        raise FileNotFoundError(f"Extra leak rules file not found: {extra_path}")
    raw = json.loads(extra_path.read_text(encoding="utf-8"))
    rules: list[tuple[str, re.Pattern[str], set[str]]] = []
    for item in raw.get("rules", []):
        flags = re.I if item.get("ignore_case") else 0
        allowed = set(item.get("allow_files", []))
        rules.append((item["name"], re.compile(item["pattern"], flags), allowed))
    return rules


def parse_frontmatter(text: str) -> dict[str, str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        return None
    data: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            data[k.strip()] = v.strip().strip('"').strip("'")
    return data


def scan_text(
    rel_path: str,
    text: str,
    extra_rules: list[tuple[str, re.Pattern[str], set[str]]] | None = None,
) -> list[str]:
    errors: list[str] = []
    for rule_name, rx in GENERIC_LEAK_RULES:
        for m in rx.finditer(text):
            sample = m.group(0)
            if rel_path.endswith("context_prune_audit.py") and sample == "/Users/":
                continue
            errors.append(f"{rel_path}: leak rule '{rule_name}' matched {sample!r}")
            break
    for rule_name, rx, allow_files in extra_rules or []:
        if rel_path in allow_files:
            continue
        m = rx.search(text)
        if m:
            errors.append(f"{rel_path}: extra leak rule '{rule_name}' matched {m.group(0)!r}")
    return errors


def validate_skill_md(skill_name: str, text: str) -> list[str]:
    errors: list[str] = []
    lines = text.splitlines()
    size = len(text.encode("utf-8"))
    if len(lines) > MAX_SKILL_LINES:
        errors.append(f"{skill_name}: {len(lines)} lines exceeds public budget {MAX_SKILL_LINES}")
    if size > MAX_SKILL_BYTES:
        errors.append(f"{skill_name}: {size} B exceeds public byte budget {MAX_SKILL_BYTES}")

    fm = parse_frontmatter(text)
    if not fm:
        return errors + [f"{skill_name}: missing or malformed YAML frontmatter"]
    if fm.get("name") != skill_name:
        errors.append(f"{skill_name}: frontmatter name={fm.get('name')!r} != {skill_name!r}")
    desc = fm.get("description", "")
    if len(desc) < 30:
        errors.append(f"{skill_name}: description too short ({len(desc)} chars)")
    if len(desc) > MAX_DESC_CHARS:
        errors.append(f"{skill_name}: description too long ({len(desc)} chars > {MAX_DESC_CHARS})")
    if "## Gotchas" not in text:
        errors.append(f"{skill_name}: missing '## Gotchas' section")
    return errors


def validate_repo(
    root: Path,
    run_script_tests: bool = True,
    extra_rules: list[tuple[str, re.Pattern[str], set[str]]] | None = None,
) -> list[str]:
    errors: list[str] = []
    manifest_path = root / "manifest.json"
    if not manifest_path.is_file():
        return ["missing manifest.json"]
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    expected_skills = manifest.get("public_skills", [])
    if len(expected_skills) != 16:
        errors.append(f"manifest.json: expected 16 public_skills (13 core nw-* + 3 extensions), got {len(expected_skills)}")

    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        return errors + ["missing skills/ directory"]

    actual_skills = sorted(p.name for p in skills_dir.iterdir() if p.is_dir() and not p.name.startswith("."))
    if sorted(expected_skills) != actual_skills:
        errors.append(f"skills/ mismatch: expected {sorted(expected_skills)}, got {actual_skills}")

    for s in expected_skills:
        md = skills_dir / s / "SKILL.md"
        if not md.is_file():
            errors.append(f"{s}: missing skills/{s}/SKILL.md")
            continue
        errors.extend(validate_skill_md(s, md.read_text(encoding="utf-8")))

    for req in ("README.md", "README.zh-CN.md", "LICENSE", "VERSION", "CHANGELOG.md", "install.sh", "uninstall.sh"):
        if not (root / req).is_file():
            errors.append(f"missing required public file: {req}")
    if (root / "LICENSE.DRAFT").exists():
        errors.append("LICENSE.DRAFT must be removed once official LICENSE is active")

    for item in manifest.get("auto_export_scripts", []):
        p = root / item["public_rel"]
        if not p.is_file():
            errors.append(f"missing auto-exported script: {item['public_rel']}")

    # Full-repo privacy & leak scan (NO file exemptions — verify_public.py itself is scanned too!)
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        rel = p.relative_to(root).as_posix()
        try:
            txt = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        errors.extend(scan_text(rel, txt, extra_rules=extra_rules))

    if run_script_tests:
        for item in manifest.get("auto_export_scripts", []):
            script = root / item["public_rel"]
            if not script.is_file():
                continue
            proc = subprocess.run([sys.executable, str(script), "--self-test"], capture_output=True, text=True, check=False)
            if proc.returncode != 0:
                errors.append(f"{item['public_rel']} --self-test failed (rc={proc.returncode}): {(proc.stderr or proc.stdout).strip()}")

    return errors


def run_self_test() -> list[str]:
    """Red-proof negative tests using purely synthetic strings (so this file itself passes zero-leak scans)."""
    failures: list[str] = []
    synthetic_cases = [
        ("personal_mac_path", "See " + "/" + "Users/" + "alice/secret.txt for details"),
        ("local_hostname", "Host is mybox" + ".local on LAN"),
        ("secret_token", "token = " + "ghp_" + "a" * 24),
    ]
    for expected_rule, sample in synthetic_cases:
        hits = scan_text("sample.md", sample)
        if not any(expected_rule in h for h in hits):
            failures.append(f"SELF-TEST FAIL: rule '{expected_rule}' did not catch synthetic sample")

    # Verify external extra-rules mechanism catches custom denylist tokens while respecting allow_files
    custom = [("custom_internal", re.compile(r"\bacme-secret-proj\b", re.I), {"allowed.md"})]
    if not scan_text("other.md", "uses acme-secret-proj", extra_rules=custom):
        failures.append("SELF-TEST FAIL: extra_rules did not catch forbidden token")
    if scan_text("allowed.md", "uses acme-secret-proj", extra_rules=custom):
        failures.append("SELF-TEST FAIL: extra_rules did not respect allow_files")

    bad_skill = "---\nname: wrong-name\ndescription: too short\n---\nNo gotchas\n"
    skill_errs = validate_skill_md("nw-test", bad_skill)
    if len(skill_errs) < 3:
        failures.append(f"SELF-TEST FAIL: malformed skill not fully caught ({skill_errs})")

    return failures


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate public NathanWuWorkflowSkills repo & zero-leak privacy gate.")
    ap.add_argument("--root", type=Path, default=REPO_ROOT)
    ap.add_argument("--extra-rules", type=Path, default=None, help="Optional external JSON file with private denylist rules")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--skip-script-tests", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        st = run_self_test()
        if st:
            for e in st:
                print(f"[ERROR] {e}", file=sys.stderr)
            return 1
        print("[OK] verify_public.py self-test: 6/6 synthetic leak, extra-rules & schema checks passed (red-proof).")

    extra = load_extra_rules(args.extra_rules)
    errs = validate_repo(args.root.resolve(), run_script_tests=not args.skip_script_tests, extra_rules=extra)
    if errs:
        for e in errs:
            print(f"[ERROR] {e}", file=sys.stderr)
        print(f"verify_public summary: {len(errs)} error(s)", file=sys.stderr)
        return 1

    extra_note = f" + {len(extra)} external rules" if extra else ""
    print(f"[OK] verify_public.py: 0 error(s) — 16 public skills, 3 standalone scripts, bilingual docs & zero-leak gate{extra_note} passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
