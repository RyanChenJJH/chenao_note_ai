# chenao-note-ai

> 将「人与 AI 的对话记录」二次整理成符合 Obsidian 知识库规范的结构化笔记。

一个 Claude Skill，接收 AI 对话导出的 markdown（Claude / Codex 等多轮对话），自动切分为按主题组织的"可复用知识单元"，判定知识类型与领域，套用标准模板，输出带完整 frontmatter 的 Obsidian 笔记。

---

## 核心能力

| 能力 | 说明 |
|---|---|
| **智能切分** | 按主题（非按知识类型）切分对话，同主题合为 1 篇，避免碎片化 |
| **类型判定** | 12 种知识类型自动匹配（概念/流程/对比/实体/案例/探究/清单/灵感 + 通用兜底） |
| **领域分类** | 4 大领域自动判定（自媒体内容/技术沉淀/时事与社会/通用方法论） |
| **忠实取舍** | 代码、表格、参数、命令等细节完整保留；寒暄、试错废棋、纯执行日志自动过滤 |
| **模板套用** | 据类型套 Obsidian 模板，仅填有内容的小节，空小节自动剔除 |
| **知识门槛** | 通篇无普适可复用知识时产出 0 篇 + 说明，不为凑数而整理 |
| **哨兵输出** | 哨兵分隔块格式，正文零转义，后端 `parseTidyOutput()` 直接解析 |

---

## 项目结构

```
chenao_note_ai/
├── README.md                     # 本文件
├── .gitignore
├── 制作方案.md                    # 设计方案、关键决策、eval 结果与最终定稿
├── 接入指南.md                    # 后端接入：输入输出契约、system prompt 拼法、解析代码、示例
├── 使用文档.md                    # 目录结构、各文件作用、重跑测试方法
├── chenao-note-ai/               # ★ Skill 本体
│   ├── SKILL.md                  #    核心：触发描述 + 9 步整理工作流 + 全部规则
│   ├── evals/
│   │   └── evals.json            #    4 份真实样本的测试用例
│   └── references/
│       ├── type-selection.md     #    12 类知识类型判定指南 + 取舍门槛 + 决策树
│       └── templates/            #    12 个 Obsidian 笔记模板（概念页/流程SOP页/对比页/实体页/案例页/探究页/清单页/灵感页/摘要页/综述MOC页/项目页/通用页）
├── chenao-note-ai.skill          # 可安装/分发的打包文件
└── chenao-note-ai-workspace/     # Eval 工作区（两轮测试产物 + 评分脚本 + benchmark）
    ├── grade_objective.py
    ├── build_grading.py
    ├── build_grading2.py
    ├── gen_benchmark.py
    ├── iteration-1/              #    第 1 轮 eval 产物
    └── iteration-2/              #    第 2 轮 eval 产物（定稿）
```

---

## 安装与使用

### 方式 1：作为 Claude Skill 直接安装

在你的 Claude 环境（Claude Desktop / Claude Code / Agent SDK）中加载 `chenao-note-ai.skill` 或 `chenao-note-ai/` 目录即可。

### 方式 2：后端 API 集成

将 skill 内容内联到 system prompt，通过 API 调用大模型完成整理。详见 **[接入指南.md](接入指南.md)**。

快速示例（TypeScript）：

```ts
import { buildSystemPrompt } from "./skillPrompt";
import { parseTidyOutput } from "./parseTidyOutput";

const SYSTEM = buildSystemPrompt("./chenao-note-ai"); // 启动时构建一次，可缓存
const raw = await callModel(SYSTEM, conversationMd, { sourceId, processingDate });
const { notes, noNotesReason } = parseTidyOutput(raw);
// notes: [{ filename: "20260602-概念-MCP原理.md", content: "---\n标题: ..." }, ...]
```

### 方式 3：手动触发

将对话 md 粘贴给加载了此 skill 的 Claude，直接说"整理这段对话"即可。

---

## Eval 结果

经过 2 轮真实样本 eval 验证并迭代定稿：

| 指标 | iteration-1 | iteration-2（定稿） |
|---|---|---|
| with-skill 通过率 | 97% | **100%** |
| vs 无 skill 基线 delta | +0.47 | **+0.61** |
| 多类型同主题切分 | 2 篇 ❌ (过度拆分) | **1 篇** ✓ |
| 项目执行类对话 | 1 篇 ❌ (不应入库) | **0 篇 (NO NOTES)** ✓ |
| 输出格式稳定性 | JSON（1 篇崩）| **哨兵块 4/4 零转义** ✓ |

---

## 输入 / 输出

### 输入
- `conversationMd`（必填）：AI 对话导出的 markdown 全文
- `sourceId`（可选）：原始对话标识，用于回填"来源"字段
- `processingDate`（可选）：整理日期 `YYYY-MM-DD`，默认今天

### 输出
哨兵分隔块格式，正文零转义：

```
<<<NOTE filename="20260602-概念-MCP原理.md">>>
---
标题: 概念-MCP原理
类型: 概念
领域: 技术沉淀
重要度: 高
状态: 草稿
来源: ["AI对话《我想开发一个MCP》(codex, 2026-05-27)"]
创建日期: 2026-06-02
更新日期: 2026-06-02
---
正文……（含任意 ASCII 引号、代码、表格，原样照写）
<<<END NOTE>>>
```

无可沉淀知识时仅输出：

```
<<<NO NOTES: 通篇是某具体项目的执行规划，无普适可复用知识>>>
```

---

## 文档导航

| 想做什么 | 看哪个 |
|---|---|
| 把 skill 接进后端 | [接入指南.md](接入指南.md) |
| 了解设计决策与 eval | [制作方案.md](制作方案.md) |
| 了解目录结构与维护方式 | [使用文档.md](使用文档.md) |

---

## License

MIT