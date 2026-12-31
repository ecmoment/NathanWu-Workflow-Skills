#!/usr/bin/env python3
"""0-Token Repeat-Fix Harden Trigger for nw-verify & pre-commit.

Enforces the '2nd rework must be hardened' law:
If candidate changed source files (staged/worktree, or HEAD under --check-head) already have >=1
unhardened `fix(...)` commit in the past --days (default 30) AND the current change touches zero
test or repo_guard files, emit [HARDEN_DUE] (and exit 1 under --strict).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

DOC_OR_DATA_EXTS = (".md", ".txt", ".json", ".lock", ".yaml", ".yml", ".toml", ".csv", ".xlsx", ".png", ".svg", ".html")


def is_guard_or_test(rel_path: str) -> bool:
    low = rel_path.replace("\\", "/").lower()
    base = Path(low).name
    return (
        "repo_guard" in low
        or "/tests/" in f"/{low}"
        or base.startswith("test_")
        or base.endswith((".test.ts", ".test.tsx", ".test.js", ".test.mjs", "_test.go", "_test.py"))
        or low.startswith(".githooks/")
        or "verify_public.py" in low
    )


def is_source_candidate(rel_path: str) -> bool:
    low = rel_path.lower()
    return bool(low) and not is_guard_or_test(rel_path) and not low.endswith(DOC_OR_DATA_EXTS)


def _git_lines(repo: Path, args: list[str]) -> list[str]:
    proc = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=5, check=False)
    if proc.returncode != 0:
        return []
    return [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]


def inspect_repo(repo: Path, days: int = 30, check_head: bool = False) -> dict:
    if not (repo / ".git").exists() and not _git_lines(repo, ["rev-parse", "--git-dir"]):
        return {"status": "NO_GIT", "harden_due": []}

    changed: set[str] = set()
    history_range = "HEAD"
    if check_head:
        subj = _git_lines(repo, ["log", "-1", "--pretty=%s"])
        if not subj or not subj[0].lower().startswith(("fix(", "fix:", "fix ")):
            return {"status": "OK_NOT_FIX_HEAD", "harden_due": []}
        changed.update(_git_lines(repo, ["show", "--name-only", "--pretty=format:", "HEAD"]))
        history_range = "HEAD~1"
    else:
        changed.update(_git_lines(repo, ["diff", "--cached", "--name-only"]))
        changed.update(_git_lines(repo, ["diff", "--name-only"]))

    if not changed:
        return {"status": "OK_CLEAN", "harden_due": []}
    if any(is_guard_or_test(f) for f in changed):
        return {"status": "OK_HAS_TEST_OR_GUARD", "harden_due": []}

    src_targets = sorted(f for f in changed if is_source_candidate(f))
    if not src_targets:
        return {"status": "OK_NON_CODE", "harden_due": []}

    cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S")
    proc = subprocess.run(
        [
            "git",
            "-C",
            str(repo),
            "log",
            history_range,
            f"--since={cutoff}",
            "--extended-regexp",
            "--grep=^fix(\\(|:| )",
            "--pretty=format:__COMMIT__%h",
            "--name-only",
        ],
        capture_output=True,
        text=True,
        timeout=5,
        check=False,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        return {"status": "OK_FIRST_TIME", "harden_due": []}

    prior_hits: Counter[str] = Counter()
    prior_shas: dict[str, list[str]] = {}
    for block in proc.stdout.split("__COMMIT__"):
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not lines:
            continue
        sha, files = lines[0], lines[1:]
        if not files or any(is_guard_or_test(f) for f in files):
            continue
        for f in set(files):
            prior_hits[f] += 1
            prior_shas.setdefault(f, []).append(sha)

    due = [
        {"file": f, "prior_unhardened_fixes": prior_hits[f], "recent_shas": prior_shas.get(f, [])[:3]}
        for f in src_targets
        if prior_hits[f] >= 1
    ]
    return {"status": "HARDEN_DUE" if due else "OK", "harden_due": due}


def run_self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.email", "t@example.com"], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.name", "T"], check=True)

        # 1st unhardened fix commit on foo.py -> check_head should still be OK (only 1st fix, 0 prior)
        (repo / "foo.py").write_text("x = 1\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(repo), "add", "foo.py"], check=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "fix(core): first patch"], check=True)
        r1 = inspect_repo(repo, days=30, check_head=True)
        assert r1["status"] in ("OK", "OK_FIRST_TIME") and not r1["harden_due"], f"1st fix wrongly flagged: {r1}"

        # 2nd edit on foo.py in worktree WITHOUT tests -> MUST trigger HARDEN_DUE (Red proof)
        (repo / "foo.py").write_text("x = 2\n", encoding="utf-8")
        r2 = inspect_repo(repo, days=30, check_head=False)
        assert r2["status"] == "HARDEN_DUE" and r2["harden_due"][0]["file"] == "foo.py", f"2nd fix missed: {r2}"

        # Adding a test file in staging -> MUST clear HARDEN_DUE (Green proof)
        (repo / "tests").mkdir()
        (repo / "tests" / "test_foo.py").write_text("assert True\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(repo), "add", "foo.py", "tests/test_foo.py"], check=True)
        r3 = inspect_repo(repo, days=30, check_head=False)
        assert r3["status"] == "OK_HAS_TEST_OR_GUARD" and not r3["harden_due"], f"Test update not recognized: {r3}"

    print("[OK] check_repeat_fix_harden self-test: 3/3 (1st fix pass, 2nd unhardened fix red-caught, test-added green-pass) passed.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="0-Token repeat-fix harden detector for nw-verify.")
    ap.add_argument("--repo", type=Path, default=Path.cwd())
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--check-head", action="store_true", help="Check HEAD fix commit against HEAD~1 history")
    ap.add_argument("--strict", action="store_true", help="Exit 1 when HARDEN_DUE is detected")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return run_self_test()

    res = inspect_repo(args.repo.resolve(), days=args.days, check_head=args.check_head)
    if res["harden_due"]:
        for item in res["harden_due"]:
            shas = ",".join(item["recent_shas"])
            print(
                f"[HARDEN_DUE] {item['file']}: 近 {args.days} 天已有 {item['prior_unhardened_fixes']} 次未补测 fix ({shas})，"
                "本次改动仍无 tests/ 或 repo_guard 更新 → 请按 nw-harden 补负向回归单测或硬门禁！"
            )
        return 1 if args.strict else 0

    print(f"[OK] repeat-fix harden check ({res['status']}): 无漏固化的二次返工文件。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
