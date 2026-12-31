"""Offline context inventory. Never emit source text, command arguments or chat."""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import sqlite3
import sys


# Only completed tool inputs. Output, titles, messages and credentials never enter the report.
QUERY = """
SELECT CASE WHEN type='dynamic_tool' AND lower(json_extract(payload_json,'$.toolName'))
                IN ('bash','run_command','execute_command') THEN 'command_execution' ELSE type END,
       CASE WHEN type='command_execution' THEN json_extract(payload_json,'$.input')
    ELSE coalesce(json_extract(payload_json,'$.input.path'),
                  json_extract(payload_json,'$.input.file_path'),
                  json_extract(payload_json,'$.input.AbsolutePath'),
                  json_extract(payload_json,'$.input.command'),
                  json_extract(payload_json,'$.input.CommandLine')) END
FROM orchestration_v2_projection_turn_items
WHERE type IN ('command_execution','dynamic_tool') AND status='completed'
  AND updated_at >= ? AND updated_at < ?
  AND CASE WHEN type='command_execution' THEN coalesce(json_extract(payload_json,'$.exitCode'),0)=0
           ELSE lower(json_extract(payload_json,'$.toolName')) IN ('read','read_file','view_file','bash','run_command','execute_command') END
"""
SKILL_PATH = re.compile(r"(?:^|[\s'\"])(?:~|\$HOME|\$\{HOME\}|/Users/[^/\s]+|/home/[^/\s]+)/(?:\.agents|\.codex|\.claude|\.gemini/config)/skills/(?:\.system/)?([\w.-]+)/SKILL\.md(?=$|[\s'\";|&)])")
READER = re.compile(r"(?:^|[;|&\n])\s*(?:/\w+/)*(?:cat|head|tail|sed|less|bat|nl|rg|grep)\s+([^;|&\n]+)")


def usage(events, names):
    counts = Counter(dict.fromkeys(sorted(names), 0))
    scanned = 0
    for kind, value in events:
        if not isinstance(value, str):
            continue
        scanned += 1
        inputs = READER.findall(value) if kind == "command_execution" else [value]
        seen = {name for arg in inputs for name in SKILL_PATH.findall(arg) if name in names}
        counts.update(seen)
    return {"completed_inputs": scanned, "hits": counts,
            "zero_candidates": [n for n in counts if not counts[n]] if sum(counts.values()) else [],
            "evidence": "T3 全局工具输入显式读取路径，每项每技能计一次。未展开通配符、脚本和其他客户端。零记录仅供核查。"}


def description(text):
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or lines[0].strip() != "---" or "---" not in lines[1:]:
        return ""
    front = lines[1:lines.index("---", 1)]
    for i, line in enumerate(front):
        if not line.startswith("description:"):
            continue
        value = line.partition(":")[2].strip()
        parts = []
        for more in front[i + 1:]:
            if more and not more[0].isspace():
                break
            parts.append(more.strip())
        if value.startswith((">", "|")):
            return ("\n" if value.startswith("|") else " ").join(parts).strip()
        return " ".join([value, *parts]).strip().strip("\"'")
    return ""


def duplicates(rules, descriptions):
    # Shared normalized 12-character spans, locations only.
    def spans(text):
        text = re.sub(r"[\W_]", "", text.lower())
        return {text[i:i+12] for i in range(len(text)-11)}

    index = {}
    for name, desc in descriptions.items():
        for key in spans(desc.split("读取命令")[0]):
            index.setdefault(key, set()).add(name)
    matches = []
    for scope, body in rules.items():
        for line, clause in enumerate(body.splitlines(), 1):
            names = set()
            for key in spans(clause):
                names.update(index.get(key, ()))
            if names:
                matches.append({"scope": scope, "line": line, "skills": sorted(names)})
    return matches


def shadow(agents, alternate):
    if not alternate:
        return "absent"
    return "possible_shadow" if agents else "alternate_only"


def audit(home, project, days):
    roots = {"global": home / ".codex", "project": project}
    agents = {k: v / "AGENTS.md" for k, v in roots.items()}
    rules = {k: p.read_text(encoding="utf-8") for k, p in agents.items() if p.is_file()}
    sizes = {k + "/AGENTS.md": p.stat().st_size if p.is_file() else 0 for k, p in agents.items()}
    memory = home / ".codex/memories/memory_summary.md"
    sizes["memory_summary.md"] = memory.stat().st_size if memory.is_file() else 0
    for k, base in (("global", home), ("project", project)):
        sizes[k + "/.claude/rules"] = sum(p.stat().st_size for p in
            (base / ".claude/rules").rglob("*.md") if p.is_file())
    descriptions = {}
    for base in (home / ".agents/skills", home / ".codex/skills", home / ".codex/skills/.system"):
        for p in sorted(base.glob("*/SKILL.md")):
            name = p.parent.name
            if p.is_file() and name not in descriptions and re.fullmatch(r"[\w.-]+", name):
                descriptions[name] = description(p.read_text(encoding="utf-8"))
    groups = Counter()
    for name, desc in descriptions.items():
        groups[name.split("-")[0]] += len(desc.encode())
    sizes["descriptions"] = sum(groups.values())
    bill = {"bytes": sizes, "total_bytes": sum(sizes.values()), "prefix_top10": groups.most_common(10),
            "scope": "静态 UTF-8 估算，.agents 与 .codex 含 .system 按目录名去重，不计插件缓存。不同客户端实际加载有别。",
            "missing_description": sorted(n for n, desc in descriptions.items() if not desc)}
    probes = {k + "/" + name: shadow(agents[k].is_file(), (base / name).is_file())
              for k, base in roots.items() for name in ("CLAUDE.md", "GEMINI.md")}
    for name, directory in (("CLAUDE.md", ".claude"), ("GEMINI.md", ".gemini")):
        probes[directory + "/" + name] = shadow(agents["global"].is_file(), (home / directory / name).is_file())
    now = datetime.now(timezone.utc)
    window = [(now - timedelta(days=n)).isoformat(timespec="milliseconds").replace("+00:00", "Z")
              for n in (days, 0)]
    db = home / ".t3/userdata/statev2.sqlite"
    with closing(sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)) as con:
        con.execute("PRAGMA query_only=ON")
        hits = usage(con.execute(QUERY, window), descriptions.keys())
    return {"bill": bill, "usage": {"days": days, **hits}, "shadow": probes,
            "duplicates": duplicates(rules, descriptions)}


def self_test():
    secret = "SECRET_SENTINEL"
    body = "---\nname: nw-a\ndescription: >-\n  只在项目创建规则模板时使用\n  " + secret + "\n---\n"
    desc = description(body)
    assert desc == "只在项目创建规则模板时使用 " + secret
    assert not description("no frontmatter\ndescription: fake")
    assert duplicates({"root": "只在项目创建规则模板时使用"}, {"nw-a": desc})
    assert not duplicates({"root": "只在项目"}, {"nw-a": desc})
    path = "/home/test/.agents/skills/nw-a/SKILL.md"
    cmd = "cat " + path
    rows = [
        ("command_execution", "completed", "2025-01-01", {"input": cmd}),
        ("command_execution", "failed", "2025-01-03", {"input": cmd}),
        ("command_execution", "completed", "2025-01-03", {"input": cmd, "exitCode": 1}),
        ("command_execution", "completed", "2025-01-03", {"input": "cat /repo/.agents/skills/nw-b/SKILL.md"}),
        ("dynamic_tool", "completed", "2025-01-03", {"toolName": "Write", "input": {"path": path}}),
        ("user_message", "completed", "2025-01-03", {"input": cmd}),
        ("command_execution", "completed", "2025-01-03", {"input": "echo " + path}),
        ("command_execution", "completed", "2025-01-03", {"input": "true", "output": cmd}),
        ("command_execution", "completed", "2025-01-03", {"input": cmd + " " + path}),
        ("dynamic_tool", "completed", "2025-01-03", {"toolName": "Read", "input": {"path": path}}),
    ]
    args = [x for t, s, d, data in rows for x in (t, s, d, json.dumps(data))]
    fixture = "WITH orchestration_v2_projection_turn_items(type,status,updated_at,payload_json) AS (VALUES " + ",".join(["(?,?,?,?)"] * len(rows)) + ") "
    with closing(sqlite3.connect(":memory:")) as con:
        con.execute("PRAGMA query_only=ON")
        events = con.execute(fixture + QUERY, args + ["2025-01-02", "2025-01-04"])
        result = usage(events, {"nw-a", "nw-b"})
        assert result["hits"] == {"nw-a": 2, "nw-b": 0}, result
        assert result["zero_candidates"] == ["nw-b"]
        assert not usage([], {"nw-b"})["zero_candidates"]
    assert shadow(True, True) == "possible_shadow"
    assert shadow(True, False) != "possible_shadow"
    assert secret not in json.dumps([result, duplicates({"root": desc}, {"nw-a": desc})])
    print("[OK] context audit: read-only SQL, negatives, privacy, duplicates and shadow")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        if not __debug__:
            parser.error("Self-test requires assertions")
        self_test()
        return 0
    project = args.project.expanduser().resolve()
    if args.days <= 0 or not project.is_dir():
        parser.error("Expected positive days and an existing project directory")
    try:
        report = audit(Path.home(), project, args.days)
    except (sqlite3.Error, OSError, UnicodeError, OverflowError) as error:
        print("Audit unavailable:", type(error).__name__, file=sys.stderr)
        return 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
