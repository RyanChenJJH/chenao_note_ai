#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build eval_metadata.json + grading.json for iteration-2 (sentinel format)."""
import os, json, importlib.util, sys

IT = sys.argv[1] if len(sys.argv) > 1 else r"E:\Work2\AI_Work\Skill\my_personal_skill\chenao_note_ai\chenao-note-ai-workspace\iteration-2"
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("go", os.path.join(HERE, "grade_objective.py"))
go = importlib.util.module_from_spec(spec); spec.loader.exec_module(go)

EVALS = {
 "single-concept-mcp": (0, "请把这份与 AI 的对话记录二次整理成符合我 Obsidian 知识库规范的、可复用的结构化知识笔记。", "单一主题合并为1篇、未拆"),
 "single-troubleshoot-claude-popup": (1, "帮我把这段 AI 对话里有价值的知识整理成我知识库的笔记，按我的模板规范来。", "保留根因(Cowork调起CLI)与4个解决方案及关键文件路径"),
 "multitype-obsidian-kb": (2, "把这份对话整理成知识笔记存进我的 Obsidian 库，按标准模板结构。", "同一主题合为1篇,对比/流程作为小节而非拆独立页"),
 "project-status-edgecase": (3, "这段对话有什么值得沉淀进知识库的，帮我整理成笔记。", "判定为项目执行类、正确产出0篇(NO NOTES)"),
}

SUBJ = {
 "single-concept-mcp::with_skill": dict(seg=(True,"1篇概念页,主题连贯"), detail=(True,"三层架构/4操作/传输方式/MCP≠脚本全保留"), human=(True,"无原话,人工块留空"), specific=(True,"单一主题恰1篇")),
 "single-concept-mcp::without_skill": dict(seg=(False,"拆成2篇,本可合一"), detail=(True,"内容保留"), human=(True,"未代笔"), specific=(False,"2篇,非1篇,自定义结构")),
 "single-troubleshoot-claude-popup::with_skill": dict(seg=(True,"1篇流程页"), detail=(True,"根因+4方案+关键路径保留"), human=(True,"人工块留空"), specific=(True,"根因与4方案齐全")),
 "single-troubleshoot-claude-popup::without_skill": dict(seg=(True,"1篇"), detail=(True,"根因方案保留"), human=(True,"未代笔"), specific=(True,"此例baseline亦达标")),
 "multitype-obsidian-kb::with_skill": dict(seg=(True,"1篇(was2):概念骨架吸收对比表/三大流程/schema为小节"), detail=(True,"文件夹树/schema/指令模板/四方案表/haiku→sonnet全保留,且对比表忠实未过度演绎"), human=(True,"未代笔"), specific=(True,"同主题合1篇,对比作小节,未拆对比页")),
 "multitype-obsidian-kb::without_skill": dict(seg=(False,"碎成4篇"), detail=(True,"内容保留但套通用结构"), human=(True,"未代笔"), specific=(False,"4篇,过碎")),
 "project-status-edgecase::with_skill": dict(seg=(True,"0篇:正确识别为项目执行类"), detail=(True,"NO NOTES,理由准确(架构/模块职责/进度/规划/配色无普适性)"), human=(True,"N/A"), specific=(True,"产出0篇 NO NOTES")),
 "project-status-edgecase::without_skill": dict(seg=(False,"产2篇,含'进度快照'(易腐,不应入库)"), detail=(True,"架构保留"), human=(True,"未代笔"), specific=(False,"产2篇且含项目执行内容,未识别为不入库")),
}

def run_grading(ename, cfg):
    rd = os.path.join(IT, ename, cfg)
    o = go.check_run(rd)
    nc = o["note_count"]; has = nc > 0
    vac = (nc == 0)  # vacuous pass when no notes
    exps = []
    exps.append({"text":"符合输出契约(哨兵块,后端可无损解析、无转义崩溃风险)","passed":bool(o["format_valid"]),
                 "evidence": ("sentinel格式良好,%d块%s"%(o.get("fmt_note_count",0), ",含NO NOTES" if o.get("no_notes") else "")) if o["format_valid"] else ("非哨兵契约(format=%s); "%o.get("format")+"; ".join(o["errors"]))[:150]})
    exps.append({"text":"所有文件名符合 YYYYMMDD-类型-主题.md","passed":bool(vac or o.get("all_filenames_ok")),
                 "evidence": ("无笔记(NO NOTES),不适用" if vac else ", ".join(n["filename"] for n in o["notes"])[:180])})
    exps.append({"text":"frontmatter必填字段完整","passed":bool(vac or o.get("all_fm_complete")),
                 "evidence": ("不适用" if vac else ("全部完整" if o.get("all_fm_complete") else "有缺失"))})
    exps.append({"text":"类型与领域均取自合法枚举","passed":bool(vac or (o.get("all_type_ok") and o.get("all_domain_ok"))),
                 "evidence": ("不适用" if vac else ", ".join("%s/%s"%(n["type_val"],n["domain_val"]) for n in o["notes"])[:140])})
    exps.append({"text":"状态均为草稿","passed":bool(vac or o.get("all_status_draft")),
                 "evidence": ("不适用" if vac else "状态=草稿")})
    s = SUBJ.get(f"{ename}::{cfg}", {})
    for key,label in (("seg","切分按主题(同主题不因多类型而拆;项目执行类应0篇)"),
                       ("detail","忠实保留关键技术细节(代码/表格/参数)"),
                       ("human","人工块未被AI代笔")):
        if key in s: exps.append({"text":label,"passed":s[key][0],"evidence":s[key][1]})
    if "specific" in s:
        exps.append({"text":"[本例] "+EVALS[ename][2],"passed":s["specific"][0],"evidence":s["specific"][1]})
    return {"eval_name":ename,"config":cfg,"expectations":exps}

atexts = ["符合输出契约(哨兵块,后端可无损解析、无转义崩溃风险)","所有文件名符合 YYYYMMDD-类型-主题.md",
 "frontmatter必填字段完整","类型与领域均取自合法枚举","状态均为草稿",
 "切分按主题(同主题不因多类型而拆;项目执行类应0篇)","忠实保留关键技术细节(代码/表格/参数)","人工块未被AI代笔"]

for ename,(eid,prompt,spec_txt) in EVALS.items():
    json.dump({"eval_id":eid,"eval_name":ename,"prompt":prompt,"assertions":atexts+["[本例] "+spec_txt]},
              open(os.path.join(IT,ename,"eval_metadata.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
    for cfg in ("with_skill","without_skill"):
        rd=os.path.join(IT,ename,cfg)
        if os.path.isdir(rd):
            json.dump(run_grading(ename,cfg), open(os.path.join(rd,"grading.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)

print("run".ljust(48),"pass/total")
for ename in EVALS:
    for cfg in ("with_skill","without_skill"):
        if os.path.isdir(os.path.join(IT,ename,cfg)):
            g=run_grading(ename,cfg); p=sum(1 for e in g["expectations"] if e["passed"]); print(f"{ename}::{cfg}".ljust(48),f"{p}/{len(g['expectations'])}")
print("done")
