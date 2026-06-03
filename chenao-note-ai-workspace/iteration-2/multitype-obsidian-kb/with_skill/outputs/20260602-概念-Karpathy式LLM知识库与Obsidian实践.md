---
标题: 概念-Karpathy式LLM知识库与Obsidian实践
类型: 概念
领域: 技术沉淀
aliases: [LLM Wiki, Karpathy知识库, Obsidian知识库]
tags: [Obsidian, Karpathy, LLM, 知识库, realclaudian, AI对话]
重要度: 高
状态: 草稿
来源: ["AI对话《我想了解obsidian，构建知识数据库，如何与Agent结合》(claude, 2026-05-30)"]
创建日期: 2026-06-02
更新日期: 2026-06-02
---

> [!note] 一句话定义
> Karpathy 提出的 LLM Wiki 思想：人类负责「策展」（判断什么值得存），LLM 负责「维护」（怎么存、怎么更新、怎么连接），把知识库的书记性维护成本转移给 AI，使个人知识库能持续演化。

## 为什么重要 / 用在哪

人类维护 Wiki 最大的成本是书记性工作——更新交叉引用、标记矛盾、保持一致性。这恰恰是 LLM 零成本擅长的事。Karpathy 的洞察是把这个成本转移给 LLM，人类只需做高价值判断（什么值得存入）。

适用场景：个人知识积累、研究笔记管理、技术学习沉淀——任何需要长期维护、跨主题连接的知识体系。

## 关键点

- **三层架构**：原始素材（Raw Sources，只读不可变）→ Wiki 层（LLM 持续维护）→ Schema（行为规则，控制 LLM 工作方式）
- **人机分工**：人类做策展判断，LLM 做格式化、链接、去重、矛盾标记等书记性维护
- **Schema 是核心**：`schema.md` 定义页面类型规范、命名规则、链接规则、标签体系，是控制 LLM 行为一致性的关键文件
- **三大操作流程**：Ingest（摄入）、Query+Save（查询并沉淀）、Lint（校验）
- **realclaudian 插件**：在 Obsidian 内部直接调用 Claude，是这套系统的"大脑"；当前默认使用 haiku 模型，复杂 Ingest 操作建议切换为 sonnet

## Obsidian 与 Claude 的四种接入方案

| 方案 | 说明 |
|------|------|
| Obsidian + MCP | 通过 MCP Server 让 Claude 直接读写 Vault |
| Local RAG | 用 Ollama/嵌入模型索引 `.md` 文件，Claude 查询 |
| Claude Projects | 把核心笔记上传为 Project Knowledge |
| Smart Connections 插件 | Obsidian 内置语义搜索 |

## 推荐 Vault 文件夹结构

```
E:\Work2\Obsidians_database\
│
├── 00_Inbox/                # 待处理区（人类放入，LLM 清空）
├── 01_Sources/              # 原始素材（只读，永不修改）
│   ├── Articles/            # obsidian-clipper 剪藏
│   ├── Papers/
│   ├── Books/
│   └── Videos/
├── 02_Wiki/                 # 核心知识库（LLM 拥有和维护）
│   ├── Concepts/            # 概念页："什么是 X"
│   ├── People/              # 人物页
│   ├── Tools/               # 工具页
│   ├── Projects/            # 项目知识
│   └── Synthesis/           # 综合分析："X 和 Y 的关系"
├── 03_Daily/                # 日记 & 灵感
├── 04_Templates/            # 页面模板
├── schema.md                # 系统配置（告诉 LLM 怎么工作）
├── index.md                 # 导航主页
└── log.md                   # 演化日志（只增不减）
```

## 三大核心操作流程

### 操作 1：Ingest（摄入）— 每次学习新内容后
```
1. 用 obsidian-clipper 把文章剪进 00_Inbox/
2. 打开 realclaudian，发送 Ingest 指令
3. Claude 自动：
   - 读取 Inbox 里的所有文件
   - 提取关键概念、人物、工具
   - 更新/创建 02_Wiki/ 中对应页面
   - 在每个页面底部添加 Sources 引用
   - 把处理完的文件移到 01_Sources/
   - 在 log.md 中记录本次摄入
```

### 操作 2：Query+Save（查询并沉淀）— 需要深度理解时
```
1. 在 realclaudian 中提问（例："Transformer 和 RNN 的核心区别是什么"）
2. 如果答案有价值，加一句："把这个分析保存到 Wiki"
3. Claude 自动在 02_Wiki/Synthesis/ 创建一个页面
4. 这个洞察永久成为知识库的一部分
```

### 操作 3：Lint（校验）— 每周一次
```
1. 打开 realclaudian，发送 Lint 指令
2. Claude 检查：
   - 有矛盾的页面
   - 孤儿页面（没有被引用）
   - 缺失的双向链接
   - 过时的内容
3. 生成健康报告，建议修复项
```

## Schema 设计示例

`schema.md` 是整个系统最重要的文件：

```markdown
## 页面类型规范
- Concept 页：定义 → 为何重要 → 核心特性 → 相关概念 → 来源
- Person 页：身份 → 核心贡献 → 代表作 → 相关概念 → 来源
- Tool 页：用途 → 核心能力 → 局限性 → 相关工具 → 来源
- Synthesis 页：问题 → 分析 → 结论 → 待解问题 → 来源

## 命名规则
- 概念用 PascalCase: TransformerArchitecture.md
- 人名用全名: AndrejKarpathy.md
- 综合分析用问句: WhatMakesLLMsGoodReasoners.md

## 链接规则
- 所有相关概念必须用 [[WikiLink]] 双向链接
- 每个页面底部必须有 ## Sources 章节

## 标签体系
- 领域: #ai #programming #science #business
- 状态: #stub #complete #needs-review
- 类型: #concept #person #tool #synthesis
```

## realclaudian 标准指令模板

**Ingest 指令：**
> 请按照 schema.md 的规范，处理 00_Inbox/ 中的所有文件。对每个文件：提取关键信息，更新或创建 02_Wiki/ 中的相关页面，确保所有页面都有正确的 WikiLink 和 Sources 引用，然后将处理完的原始文件移到 01_Sources/ 对应子目录，最后在 log.md 中追加本次摄入记录。

**Lint 指令：**
> 请扫描 02_Wiki/ 中的所有文件，找出：1）有内容矛盾的页面，2）没有被其他页面引用的孤儿页面，3）应该有但缺失的 WikiLink，4）超过 3 个月未更新且内容可能过时的页面。生成一份健康报告。

## 实施路径

```
第一步（现在）：创建文件夹结构 + schema.md + 模板文件
第二步（本周）：往 00_Inbox/ 放入 5-10 篇你最近在看的文章，跑一次 Ingest
第三步（下周）：根据实际效果调整 schema.md
第四步（持续）：每天 Capture → 每周 Ingest + Lint → 知识自然积累
```

> [!warning] 常见误区 / 边界
> - realclaudian 默认使用 haiku 模型，对于复杂的 Ingest 操作（读多文件、跨页面更新）建议在插件设置中切换为 sonnet，否则质量可能不稳定。
> - schema.md 定义的行为规则需要持续根据实际使用迭代调整，不是一次性配置完就完成的。
> - Karpathy 原文：https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f

## 相关页面
- [[实体-realclaudian插件]]
- [[概念-MCP原理]]

## 来源
- AI对话《我想了解obsidian，构建知识数据库，如何与Agent结合》(claude, 2026-05-30)
