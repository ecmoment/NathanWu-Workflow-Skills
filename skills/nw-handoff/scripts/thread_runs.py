#!/usr/bin/env python3
"""0-token read-only check: T3 thread handoff threshold (runs/items) + machine-wide subagent concurrency throttle.

Thread id resolution order:
  1. --thread argument or T3CODE_THREAD_ID env var
  2. Unambiguous active ('running') top-level thread whose project workspace_root matches --cwd (default: current directory)

Prints one status line and always exits 0 in normal mode (advisory, never blocks the caller):
  HANDOFF_DUE runs=N items=M global_running_subagents=G ... -> run `nw-handoff create` and append resume prompt
  OK runs=N items=M global_running_subagents=G [WAVE_THROTTLE ...]
  UNKNOWN <reason> global_running_subagents=G
"""
from __future__ import annotations

import argparse
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

DB = Path.home() / ".t3" / "userdata" / "statev2.sqlite"
DEFAULT_MAX_RUNS = 25
DEFAULT_MAX_ITEMS = 500
DEFAULT_MAX_GLOBAL_SUBAGENTS = 5


def _resolve_thread_by_cwd(con: sqlite3.Connection, cwd: Path) -> tuple[str | None, str]:
    try:
        resolved_cwd = cwd.resolve()
    except OSError:
        return None, "cwd cannot be resolved"

    best_pid: str | None = None
    best_len = -1
    for pid, ws_root in con.execute(
        "SELECT project_id, workspace_root FROM projection_projects WHERE deleted_at IS NULL AND workspace_root IS NOT NULL"
    ):
        if not ws_root:
            continue
        try:
            root_path = Path(ws_root).resolve()
        except OSError:
            continue
        if resolved_cwd == root_path or root_path in resolved_cwd.parents:
            plen = len(str(root_path))
            if plen > best_len:
                best_len = plen
                best_pid = pid

    if not best_pid:
        return None, "no T3 project matches cwd"

    rows = con.execute(
        """
        SELECT DISTINCT t.thread_id
        FROM orchestration_v2_projection_threads t
        JOIN orchestration_v2_projection_runs r ON r.thread_id = t.thread_id
        WHERE t.deleted_at IS NULL
          AND t.project_id = ?
          AND r.status = 'running'
          AND t.thread_id NOT IN (
            SELECT child_thread_id
            FROM orchestration_v2_projection_subagents
            WHERE child_thread_id IS NOT NULL
          )
        """,
        (best_pid,),
    ).fetchall()
    if len(rows) == 1:
        return rows[0][0], "cwd"
    if len(rows) > 1:
        return None, f"ambiguous cwd ({len(rows)} running top-level threads in project; pass --thread)"
    return None, "no running top-level thread in matched T3 project"


def check(
    thread_id: str,
    max_runs: int = DEFAULT_MAX_RUNS,
    max_items: int = DEFAULT_MAX_ITEMS,
    max_global_subagents: int = DEFAULT_MAX_GLOBAL_SUBAGENTS,
    db: Path = DB,
    cwd: Path | None = None,
) -> str:
    if not db.is_file():
        return "UNKNOWN t3 state db not found"
    con = sqlite3.connect(f"{db.resolve().as_uri()}?mode=ro", uri=True)
    try:
        global_running = con.execute(
            "SELECT COUNT(*) FROM orchestration_v2_projection_subagents WHERE status = 'running'"
        ).fetchone()[0]

        resolved_tid = thread_id.strip()
        source_tag = ""
        if not resolved_tid:
            fallback_tid, reason = _resolve_thread_by_cwd(con, cwd or Path.cwd())
            if not fallback_tid:
                throttle = (
                    f" [WAVE_THROTTLE global_running_subagents={global_running}>={max_global_subagents}: 跨窗口并发已满，新波次限 ≤2 或转串行]"
                    if global_running >= max_global_subagents
                    else ""
                )
                return f"UNKNOWN {reason} global_running_subagents={global_running}{throttle}"
            resolved_tid = fallback_tid
            source_tag = " resolved=cwd"

        runs = con.execute(
            "SELECT COUNT(*) FROM orchestration_v2_projection_runs WHERE thread_id = ?",
            (resolved_tid,),
        ).fetchone()[0]
        row = con.execute(
            "SELECT item_count FROM orchestration_v2_projection_thread_item_counts WHERE thread_id = ?",
            (resolved_tid,),
        ).fetchone()
    finally:
        con.close()

    throttle = (
        f" [WAVE_THROTTLE global_running_subagents={global_running}>={max_global_subagents}: 跨窗口并发已满，新波次限 ≤2 或转串行]"
        if global_running >= max_global_subagents
        else ""
    )
    if not runs:
        return f"UNKNOWN thread has no runs in t3 state db global_running_subagents={global_running}{throttle}"

    items = row[0] if row else 0
    reasons: list[str] = []
    if runs > max_runs:
        reasons.append(f"runs>{max_runs}")
    if items > max_items:
        reasons.append(f"items>{max_items}")
    if reasons:
        why = ",".join(reasons)
        return (
            f"HANDOFF_DUE runs={runs} items={items} global_running_subagents={global_running}"
            f"{source_tag} ({why}): 收口时按 nw-handoff create 落交接单并在回复末尾附恢复口令{throttle}"
        )
    return f"OK runs={runs} items={items} global_running_subagents={global_running}{source_tag}{throttle}"


def run_self_test() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        db = tmp_path / "statev2.sqlite"
        proj_dir = tmp_path / "repo_a"
        sub_dir = proj_dir / "src"
        sub_dir.mkdir(parents=True)

        con = sqlite3.connect(db)
        try:
            con.executescript(
                """
                CREATE TABLE projection_projects (
                    project_id TEXT PRIMARY KEY,
                    title TEXT,
                    workspace_root TEXT,
                    deleted_at TEXT
                );
                CREATE TABLE orchestration_v2_projection_threads (
                    thread_id TEXT PRIMARY KEY,
                    project_id TEXT,
                    deleted_at TEXT
                );
                CREATE TABLE orchestration_v2_projection_runs (
                    run_id TEXT PRIMARY KEY,
                    thread_id TEXT,
                    status TEXT
                );
                CREATE TABLE orchestration_v2_projection_thread_item_counts (
                    thread_id TEXT PRIMARY KEY,
                    item_count INTEGER
                );
                CREATE TABLE orchestration_v2_projection_subagents (
                    subagent_id TEXT PRIMARY KEY,
                    thread_id TEXT,
                    child_thread_id TEXT,
                    status TEXT
                );
                """
            )
            con.execute("INSERT INTO projection_projects VALUES ('p1', 'RepoA', ?, NULL)", (str(proj_dir),))
            con.execute("INSERT INTO orchestration_v2_projection_threads VALUES ('t_ok', 'p1', NULL)")
            con.execute("INSERT INTO orchestration_v2_projection_threads VALUES ('t_runs', 'p1', NULL)")
            con.execute("INSERT INTO orchestration_v2_projection_threads VALUES ('t_items', 'p1', NULL)")
            for i in range(10):
                st = "running" if i == 9 else "completed"
                con.execute("INSERT INTO orchestration_v2_projection_runs VALUES (?, 't_ok', ?)", (f"r_ok_{i}", st))
            for i in range(26):
                con.execute("INSERT INTO orchestration_v2_projection_runs VALUES (?, 't_runs', 'completed')", (f"r_rn_{i}",))
            for i in range(15):
                con.execute("INSERT INTO orchestration_v2_projection_runs VALUES (?, 't_items', 'completed')", (f"r_it_{i}",))
            con.execute("INSERT INTO orchestration_v2_projection_thread_item_counts VALUES ('t_ok', 180)")
            con.execute("INSERT INTO orchestration_v2_projection_thread_item_counts VALUES ('t_runs', 300)")
            con.execute("INSERT INTO orchestration_v2_projection_thread_item_counts VALUES ('t_items', 620)")
            con.execute("INSERT INTO orchestration_v2_projection_subagents VALUES ('s1', 't_ok', 'child_1', 'running')")
            con.commit()
        finally:
            con.close()

        failures: list[str] = []
        r1 = check("t_ok", db=db)
        if not r1.startswith("OK runs=10 items=180 global_running_subagents=1"):
            failures.append(f"case1 expected OK, got: {r1}")

        r2 = check("t_runs", db=db)
        if "HANDOFF_DUE" not in r2 or "runs>25" not in r2:
            failures.append(f"case2 expected HANDOFF_DUE runs>25, got: {r2}")

        r3 = check("t_items", db=db)
        if "HANDOFF_DUE" not in r3 or "items>500" not in r3:
            failures.append(f"case3 expected HANDOFF_DUE items>500, got: {r3}")

        r4 = check("", db=db, cwd=sub_dir)
        if not r4.startswith("OK runs=10 items=180 global_running_subagents=1 resolved=cwd"):
            failures.append(f"case4 expected cwd fallback to t_ok, got: {r4}")

        con = sqlite3.connect(db)
        try:
            for idx in range(2, 6):
                con.execute(
                    "INSERT INTO orchestration_v2_projection_subagents VALUES (?, 't_ok', ?, 'running')",
                    (f"s{idx}", f"child_{idx}"),
                )
            con.execute("INSERT INTO orchestration_v2_projection_runs VALUES ('r_amb', 't_items', 'running')")
            con.commit()
        finally:
            con.close()

        r5 = check("t_ok", db=db)
        if "WAVE_THROTTLE global_running_subagents=5>=5" not in r5:
            failures.append(f"case5 expected WAVE_THROTTLE at 5 running subagents, got: {r5}")

        r6 = check("", db=db, cwd=sub_dir)
        if not r6.startswith("UNKNOWN ambiguous cwd") or "WAVE_THROTTLE" not in r6:
            failures.append(f"case6 expected ambiguous cwd refusal + WAVE_THROTTLE, got: {r6}")

        if failures:
            for f in failures:
                print(f"[ERROR] {f}", file=sys.stderr)
            return 1
        print("[OK] thread_runs.py self-test: 6/6 cases passed (25-run gate, 500-item gate, cwd fallback, ambiguity guard, global WAVE_THROTTLE).")
        return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--thread", default=os.environ.get("T3CODE_THREAD_ID", ""))
    ap.add_argument("--max-runs", type=int, default=DEFAULT_MAX_RUNS)
    ap.add_argument("--max-items", type=int, default=DEFAULT_MAX_ITEMS)
    ap.add_argument("--max-global-subagents", type=int, default=DEFAULT_MAX_GLOBAL_SUBAGENTS)
    ap.add_argument("--cwd", type=Path, default=Path.cwd())
    ap.add_argument("--db", type=Path, default=DB)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    print(
        check(
            args.thread,
            max_runs=args.max_runs,
            max_items=args.max_items,
            max_global_subagents=args.max_global_subagents,
            db=args.db,
            cwd=args.cwd,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
