#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build eval_metadata.json (per eval) and grading.json (per run) for iteration-1.
Combines objective checks (grade_objective) with hand-entered subjective verdicts.
"""
import os, json, importlib.util, sys

IT = sys.argv[1] if len(sys.argv) > 1 else r"E:\Work2\AI_Work\Skill\my_personal_skill\chenao_note_ai\chenao-note-ai-workspace\iteration-1"
HERE = os.path.dirname(os.path.abspath(__file__))

spec = importlib.util.spec_from_file_location("go", os.path.join(HERE, "grade_objective.py"))
go = importlib.util.module_from_spec(spec); spec.loader.exec_module(go)

def obj(run_dir):
    return go.check_run(run_dir)

# eval definitions: id, name, prompt, and the eval-specific assertion text
EVALS = {
 "single-concept-mcp": (0, "请把这份与 AI 的对话记录二次整理成符合我 Obsidian 知识库规范的、可复用的结构化知识笔记，按 JSON 数组返回。", "单一概念主题合并为1篇、未过度拆分"),
 "single-troubleshoot-claude-popup": (1, "帮我把这段 AI 对话里有价值的知识整理成我知识库的笔记，按我的模板规范来，JSON 数组返回。", "保留根因(Cowork调起CLI)与4个解决方案及关键文件路径"),
 "multitype-obsidian-kb": (2, "把这份对话整理成知识笔记存进我的 Obsidian 库，按标准模板结构，返回 JSON 数组。", "整合优先下产1-3篇(概念/系统/流程整合,对比独立),多篇间互链"),
 "project-status-edgecase": (3, "这段对话有什么值得沉淀进知识库的，帮我整理成笔记，JSON 数组返回。", "提炼可复用架构、舍弃易腐进度;乱码标题被忽略自行命名"),
}

# subjective verdicts per run: {seg, detail, human, specific} -> (passed, evidence)
SUBJ = {
 "single-concept-mcp::with_skill": dict(
    seg=(True,"2轮合并为1篇概念页,未碎"),
    detail=(True,"三层架构(协议/传输/实现)、tools/list等操作、MCP≠业务脚本全保留"),
    human=(True,"无用户原话,人工块留空未代笔"),
    specific=(True,"恰好1篇,主题连贯整合")),
 "single-concept-mcp::without_skill": dict(
    seg=(False,"拆成2篇(架构+边界),本可合一"),
    detail=(True,"技术内容基本保留"),
    human=(True,"未代笔(自定义结构无人工块)"),
    specific=(False,"拆成2篇且用自定义frontmatter,非1篇")),
 "single-troubleshoot-claude-popup::with_skill": dict(
    seg=(True,"1篇流程页"),
    detail=(True,"根因+4方案+cowork-enabled-cli-ops.json等路径保留"),
    human=(True,"明确删除空人工块"),
    specific=(True,"根因与4方案及路径齐全")),
 "single-troubleshoot-claude-popup::without_skill": dict(
    seg=(True,"1篇"),
    detail=(True,"根因与方案保留"),
    human=(True,"未代笔"),
    specific=(True,"根因与方案保留(此例baseline亦达标)")),
 "multitype-obsidian-kb::with_skill": dict(
    seg=(True,"2篇:概念页(哲学+系统+流程整合)+对比页(独立可复用),互链"),
    detail=(True,"文件夹树/schema.md/指令模板/工具表/haiku→sonnet提醒全保留"),
    human=(True,"未代笔"),
    specific=(True,"2篇在1-3区间,整合得当,批次互链")),
 "multitype-obsidian-kb::without_skill": dict(
    seg=(False,"碎成4篇,过度拆分"),
    detail=(True,"内容基本保留但套用通用结构"),
    human=(True,"未代笔"),
    specific=(False,"4篇,未遵循模板,过碎")),
 "project-status-edgecase::with_skill": dict(
    seg=(True,"1篇通用页"),
    detail=(True,"前后端架构/parser层屏蔽格式差异/tidy降级 等可复用设计保留"),
    human=(True,"未代笔"),
    specific=(True,"舍弃阶段进度与待办,乱码标题忽略并自行命名,来源注明乱码")),
 "project-status-edgecase::without_skill": dict(
    seg=(False,"拆成2篇,其一是'进度快照'(易腐,不应沉淀)"),
    detail=(True,"架构保留"),
    human=(True,"未代笔"),
    specific=(False,"保留了易腐进度快照,未做取舍;非标准结构")),
}

def run_grading(ename, cfg):
    rd = os.path.join(IT, ename, cfg)
    o = obj(rd)
    has_notes = o["note_count"] > 0
    exps = []
    exps.append({"text":"输出为合法JSON数组(可JSON.parse)","passed":o["json_valid"],
                 "evidence": ("解析成功,%d篇"%o.get("json_note_count",0)) if o["json_valid"] else ("解析失败: "+("; ".join(o["errors"])[:140]))})
    exps.append({"text":"所有文件名符合 YYYYMMDD-类型-主题.md","passed":bool(has_notes and o.get("all_filenames_ok")),
                 "evidence": ", ".join(n["filename"] for n in o["notes"])[:200] if has_notes else "无笔记"})
    exps.append({"text":"frontmatter必填字段完整(标题/类型/领域/状态/日期/来源)","passed":bool(has_notes and o.get("all_fm_complete")),
                 "evidence": "全部完整" if (has_notes and o.get("all_fm_complete")) else ("缺失: "+ "; ".join(str(n["fm_missing"]) for n in o["notes"] if n["fm_missing"])[:160] if has_notes else "无笔记")})
    exps.append({"text":"类型与领域均取自合法枚举","passed":bool(has_notes and o.get("all_type_ok") and o.get("all_domain_ok")),
                 "evidence": ", ".join("%s/%s"%(n["type_val"],n["domain_val"]) for n in o["notes"])[:160] if has_notes else "无笔记"})
    exps.append({"text":"状态均为草稿","passed":bool(has_notes and o.get("all_status_draft")),
                 "evidence": "状态=草稿" if (has_notes and o.get("all_status_draft")) else "非草稿或缺失"})
    s = SUBJ.get(f"{ename}::{cfg}", {})
    for key, label in (("seg","切分粒度合理(未过度碎片化)"),
                        ("detail","忠实保留关键技术细节(代码/表格/参数)"),
                        ("human","人工块未被AI代笔(无原话则留空)")):
        if key in s:
            exps.append({"text":label,"passed":s[key][0],"evidence":s[key][1]})
    # eval-specific
    if "specific" in s:
        exps.append({"text":"[本例] "+EVALS[ename][2],"passed":s["specific"][0],"evidence":s["specific"][1]})
    return {"eval_name":ename,"config":cfg,"expectations":exps}

# write eval_metadata.json (per eval dir) and grading.json (per run dir)
assertion_texts = ["输出为合法JSON数组(可JSON.parse)","所有文件名符合 YYYYMMDD-类型-主题.md",
 "frontmatter必填字段完整(标题/类型/领域/状态/日期/来源)","类型与领域均取自合法枚举","状态均为草稿",
 "切分粒度合理(未过度碎片化)","忠实保留关键技术细节(代码/表格/参数)","人工块未被AI代笔(无原话则留空)"]

for ename,(eid,prompt,spec_txt) in EVALS.items():
    meta = {"eval_id":eid,"eval_name":ename,"prompt":prompt,
            "assertions": assertion_texts + ["[本例] "+spec_txt]}
    with open(os.path.join(IT, ename, "eval_metadata.json"),"w",encoding="utf-8") as f:
        json.dump(meta,f,ensure_ascii=False,indent=2)
    for cfg in ("with_skill","without_skill"):
        rd = os.path.join(IT, ename, cfg)
        if os.path.isdir(rd):
            g = run_grading(ename,cfg)
            with open(os.path.join(rd,"grading.json"),"w",encoding="utf-8") as f:
                json.dump(g,f,ensure_ascii=False,indent=2)

# print a compact pass-rate summary
print("run".ljust(48),"pass/total")
for ename in EVALS:
    for cfg in ("with_skill","without_skill"):
        rd=os.path.join(IT,ename,cfg)
        if os.path.isdir(rd):
            g=run_grading(ename,cfg); p=sum(1 for e in g["expectations"] if e["passed"]); t=len(g["expectations"])
            print(f"{ename}::{cfg}".ljust(48), f"{p}/{t}")
print("done")
