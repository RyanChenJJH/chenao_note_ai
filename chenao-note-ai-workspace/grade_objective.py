#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Objective assertion checks for chenao-note-ai eval runs.
Reusable across iterations. Run: python grade_objective.py <iteration-dir>
Prints a JSON summary keyed by run id (eval_name-config).
"""
import sys, os, json, re, glob

TYPE_ENUM = ["概念","流程","对比","实体","案例","探究","清单","灵感","通用","摘要","综述","项目"]
DOMAIN_ENUM = ["自媒体内容","技术沉淀","时事与社会","通用方法论"]
REQUIRED_FM = ["标题","类型","领域","状态","创建日期","更新日期","来源"]
FNAME_RE = re.compile(r"^\d{8}-(" + "|".join(TYPE_ENUM) + r")-.+\.md$")

def parse_frontmatter(text):
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end == -1:
        return None
    block = text[3:end]
    fm = {}
    for line in block.splitlines():
        m = re.match(r"^([^:\s][^:]*):\s*(.*)$", line)
        if m:
            fm[m.group(1).strip()] = m.group(2).strip()
    return fm

NOTE_RE = re.compile(r'<<<NOTE\s+filename="(.*?)">>>\r?\n(.*?)\r?\n<<<END NOTE>>>', re.DOTALL)
NONOTES_RE = re.compile(r'<<<NO NOTES:(.*?)>>>', re.DOTALL)

def check_run(run_dir):
    out = os.path.join(run_dir, "outputs")
    res = {"json_valid": False, "format_valid": False, "format": None,
           "note_count": 0, "fmt_note_count": 0, "no_notes": False, "notes": [], "errors": []}
    # 1a. sentinel format (iteration-2+, with_skill) — output.txt
    ot = os.path.join(out, "output.txt")
    oj = os.path.join(out, "output.json")
    if os.path.isfile(ot):
        res["format"] = "sentinel"
        with open(ot, encoding="utf-8") as f:
            raw = f.read()
        blocks = NOTE_RE.findall(raw)
        nono = NONOTES_RE.search(raw)
        stray = raw
        for m in NOTE_RE.finditer(raw):
            stray = stray.replace(m.group(0), "")
        stray = NONOTES_RE.sub("", stray).strip()
        if blocks:
            res["format_valid"] = True   # well-formed note blocks present
            res["fmt_note_count"] = len(blocks)
            res["json_valid"] = True      # sentinel needs no escaping -> backend-parseable
            res["json_note_count"] = len(blocks)
            if stray:
                res["errors"].append("stray text outside blocks: " + stray[:80])
        elif nono:
            res["format_valid"] = True    # explicit no-notes is valid
            res["no_notes"] = True
            res["json_valid"] = True
            res["json_note_count"] = 0
            res["no_notes_reason"] = nono.group(1).strip()[:140]
        else:
            res["errors"].append("output.txt has no valid <<<NOTE>>> or <<<NO NOTES>>>")
    # 1b. JSON format (baseline / iteration-1) — output.json
    elif os.path.isfile(oj):
        res["format"] = "json"
        try:
            with open(oj, encoding="utf-8") as f:
                data = json.load(f)
            res["json_valid"] = True
            if isinstance(data, list):
                res["json_note_count"] = len(data)
        except Exception as e:
            res["errors"].append("JSON parse: " + str(e)[:120])
    else:
        res["errors"].append("no output.txt or output.json")
    # 2. structural checks against .md files (robust even if JSON broke)
    md_files = [p for p in glob.glob(os.path.join(out, "*.md"))]
    res["note_count"] = len(md_files)
    for p in md_files:
        name = os.path.basename(p)
        with open(p, encoding="utf-8") as f:
            text = f.read()
        fm = parse_frontmatter(text) or {}
        note = {
            "filename": name,
            "filename_ok": bool(FNAME_RE.match(name)),
            "fm_missing": [k for k in REQUIRED_FM if k not in fm],
            "type_ok": fm.get("类型") in TYPE_ENUM,
            "type_val": fm.get("类型"),
            "domain_ok": fm.get("领域") in DOMAIN_ENUM,
            "domain_val": fm.get("领域"),
            "status_draft": fm.get("状态") == "草稿",
            "len_chars": len(text),
        }
        res["notes"].append(note)
    # roll-ups
    if res["notes"]:
        res["all_filenames_ok"] = all(n["filename_ok"] for n in res["notes"])
        res["all_fm_complete"] = all(not n["fm_missing"] for n in res["notes"])
        res["all_type_ok"] = all(n["type_ok"] for n in res["notes"])
        res["all_domain_ok"] = all(n["domain_ok"] for n in res["notes"])
        res["all_status_draft"] = all(n["status_draft"] for n in res["notes"])
    return res

def main():
    it = sys.argv[1]
    summary = {}
    for eval_dir in sorted(glob.glob(os.path.join(it, "*"))):
        if not os.path.isdir(eval_dir):
            continue
        ename = os.path.basename(eval_dir)
        for cfg in ("with_skill", "without_skill", "old_skill"):
            rd = os.path.join(eval_dir, cfg)
            if os.path.isdir(rd):
                summary[f"{ename}::{cfg}"] = check_run(rd)
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
