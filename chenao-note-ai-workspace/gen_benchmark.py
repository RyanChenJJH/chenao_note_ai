#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate benchmark.json (schema the eval-viewer reads) from my run dirs.
Layout: <iteration>/<eval_name>/<config>/{grading.json,timing.json,outputs/}
Reusable across iterations."""
import os, json, math, sys
from datetime import datetime, timezone

IT = sys.argv[1] if len(sys.argv) > 1 else r"E:\Work2\AI_Work\Skill\my_personal_skill\chenao_note_ai\chenao-note-ai-workspace\iteration-1"
SKILL = "chenao-note-ai"
NOTES = [
  "iteration-2: with_skill 通过率 100%（iter1 为 97%）。针对用户反馈的三项修复全部生效。",
  "切分修复：Karpathy 那篇 2篇→1篇（概念骨架吸收四方案对比表/三大流程/schema 为小节，对比表忠实保留未过度演绎）；其余维持 1 篇。『按主题切不按类型切』已落地。",
  "取舍修复：项目执行类对话（zoom-out）正确产出 0 篇（输出 NO NOTES，理由准确——架构/模块职责/进度/规划/配色无普适性）。普适性门槛生效。",
  "格式修复：改哨兵分隔块后，4/4 with_skill 输出格式良好、零转义、后端可无损解析；iter1 的 JSON 转义崩溃在结构上已不可能再发生。",
  "baseline（无 skill，沿用 iter1 输出）按新契约重评后 38.9%：它不产哨兵格式、且仍过度拆分(2/4篇)、保留项目执行内容——印证 skill 的增量价值。",
  "区分度：与 iter1 一致，最简单的 troubleshoot 用例 baseline 仍接近达标（结构合规但不符哨兵契约）；技能价值随对话复杂度上升而放大。",
]

def stats(vals):
    if not vals: return {"mean":0.0,"stddev":0.0,"min":0.0,"max":0.0}
    n=len(vals); m=sum(vals)/n
    sd=math.sqrt(sum((x-m)**2 for x in vals)/(n-1)) if n>1 else 0.0
    return {"mean":round(m,4),"stddev":round(sd,4),"min":round(min(vals),4),"max":round(max(vals),4)}

results={}
runs=[]
for ename in sorted(os.listdir(IT)):
    ed=os.path.join(IT,ename)
    if not os.path.isdir(ed): continue
    meta=os.path.join(ed,"eval_metadata.json")
    eid=ename
    if os.path.isfile(meta):
        try: eid=json.load(open(meta,encoding="utf-8")).get("eval_id",ename)
        except: pass
    for cfg in ("with_skill","without_skill"):
        rd=os.path.join(ed,cfg)
        g=os.path.join(rd,"grading.json")
        if not os.path.isfile(g): continue
        grading=json.load(open(g,encoding="utf-8"))
        exps=grading.get("expectations",[])
        passed=sum(1 for e in exps if e.get("passed")); total=len(exps)
        pr=passed/total if total else 0.0
        t=os.path.join(rd,"timing.json"); secs=0.0; toks=0
        if os.path.isfile(t):
            td=json.load(open(t,encoding="utf-8")); secs=td.get("total_duration_seconds",0.0); toks=td.get("total_tokens",0)
        results.setdefault(cfg,[]).append({"pr":pr,"secs":secs,"toks":toks})
        runs.append({"eval_id":eid,"configuration":cfg,"run_number":1,
            "result":{"pass_rate":round(pr,4),"passed":passed,"failed":total-passed,"total":total,
                      "time_seconds":secs,"tokens":toks,"tool_calls":0,"errors":0},
            "expectations":exps,"notes":[]})

run_summary={}
for cfg,rs in results.items():
    run_summary[cfg]={"pass_rate":stats([r["pr"] for r in rs]),
                      "time_seconds":stats([r["secs"] for r in rs]),
                      "tokens":stats([r["toks"] for r in rs])}
a=run_summary.get("with_skill",{}); b=run_summary.get("without_skill",{})
run_summary["delta"]={
    "pass_rate":f'{a.get("pass_rate",{}).get("mean",0)-b.get("pass_rate",{}).get("mean",0):+.2f}',
    "time_seconds":f'{a.get("time_seconds",{}).get("mean",0)-b.get("time_seconds",{}).get("mean",0):+.1f}',
    "tokens":f'{a.get("tokens",{}).get("mean",0)-b.get("tokens",{}).get("mean",0):+.0f}'}

eval_ids=sorted({r["eval_id"] for r in runs}, key=lambda x:str(x))
bench={"metadata":{"skill_name":SKILL,
    "skill_path":r"E:\Work2\AI_Work\Skill\my_personal_skill\chenao_note_ai\chenao-note-ai",
    "executor_model":"claude-sonnet-4-6","analyzer_model":"claude-opus-4-8",
    "timestamp":datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "evals_run":eval_ids,"runs_per_configuration":1},
    "runs":runs,"run_summary":run_summary,"notes":NOTES}

out=os.path.join(IT,"benchmark.json")
json.dump(bench,open(out,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
print("wrote",out)
print("with_skill mean pass_rate:",run_summary.get("with_skill",{}).get("pass_rate",{}).get("mean"))
print("without_skill mean pass_rate:",run_summary.get("without_skill",{}).get("pass_rate",{}).get("mean"))
print("delta:",run_summary["delta"])
