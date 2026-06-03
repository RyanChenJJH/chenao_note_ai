---
标题: 概念-Karpathy LLM Wiki知识库系统设计
类型: 概念
领域: 技术沉淀
aliases: []
tags: [Obsidian, Karpathy, 知识管理, LLM, realclaudian]
重要度: 高
状态: 草稿
来源: ["AI对话《我想了解obsidian，构建知识数据库，如何与Agent结合》(claude, 2026-05-30)"]
创建日期: 2026-06-02
更新日期: 2026-06-02
---

> [!note] 一句话定义
> Karpathy 提出将 LLM 作为 Wiki 的「维护者」，人类只做策展（判断什么值得存入），LLM 负责书记性工作（更新引用、消除矛盾、保持一致性），从而让个人知识库能以极低摩擦持续演化。

## 为什么重要 / 用在哪

人类维护 Wiki 最大的成本是**书记性工作**——更新交叉引用、标记矛盾条目、保持全库一致性。这恰恰是 LLM 零成本擅长的事。Karpathy 的洞察是将这部分工作彻底交给 LLM，使知识库从「人工整理负担」变成「人类决策 + LLM 执行」的协作系统。

适用场景：个人知识管理、技术沉淀、长期知识积累、任何需要维护大量相互引用笔记的场景。

## 关键点

**三层架构：**
```
原始素材（Raw Sources）  →  Wiki 层（LLM 维护）  →  Schema（行为规则）
    不可变                     持续演化               控制 LLM 行为
```

**角色分工：**
- 人类负责 → 判断什么值得存入（策展）
- LLM 负责 → 怎么存、怎么更新、怎么连接（维护）

**Karpathy 内容原文：** `https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f`

## 文件夹结构设计（针对 E:\Work2\Obsidians_database）

```
E:\Work2\Obsidians_database\
│
├── 00_Inbox/                # 待处理区（人类放入，LLM 清空）
│
├── 01_Sources/              # 原始素材（只读，永不修改）
│   ├── Articles/            # 文章（obsidian-clipper 剪藏）
│   ├── Papers/              # 论文 PDF 摘录
│   ├── Books/               # 书籍笔记/摘录
│   └── Videos/              # 视频笔记
│
├── 02_Wiki/                 # 核心知识库（LLM 拥有和维护）
│   ├── Concepts/            # 概念页
│   ├── People/              # 人物页
│   ├── Tools/               # 工具页
│   ├── Projects/            # 项目知识
│   └── Synthesis/           # 综合分析
│
├── 03_Daily/                # 日记 & 灵感
│
├── 04_Templates/            # 页面模板
│   ├── Concept.md
│   ├── Person.md
│   ├── Tool.md
│   ├── Source.md
│   └── Synthesis.md
│
├── schema.md                # 系统配置（告诉 LLM 怎么工作）
├── index.md                 # 导航主页
└── log.md                   # 演化日志（只增不减）
```

## 三大核心操作

### 操作 1：Ingest（摄入）— 每次学习新内容后
1. 用 obsidian-clipper 把文章剪进 `00_Inbox/`
2. 打开 realclaudian，发送 Ingest 指令
3. Claude 自动：读取 Inbox 文件 → 提取关键概念/人物/工具 → 更新/创建 `02_Wiki/` 对应页面 → 添加 Sources 引用 → 将处理完文件移至 `01_Sources/` → 在 `log.md` 记录本次摄入

**Ingest 指令模板：**
> 请按照 schema.md 的规范，处理 00_Inbox/ 中的所有文件。对每个文件：提取关键信息，更新或创建 02_Wiki/ 中的相关页面，确保所有页面都有正确的 WikiLink 和 Sources 引用，然后将处理完的原始文件移到 01_Sources/ 对应子目录，最后在 log.md 中追加本次摄入记录。

### 操作 2：Query+Save（查询并沉淀）— 需要深度理解时
1. 在 realclaudian 中提问
2. 答案有价值时加一句："把这个分析保存到 Wiki"
3. Claude 在 `02_Wiki/Synthesis/` 自动创建页面

### 操作 3：Lint（校验）— 每周一次
1. 打开 realclaudian，发送 Lint 指令
2. Claude 检查：矛盾页面、孤儿页面、缺失双向链接、过时内容
3. 生成健康报告

**Lint 指令模板：**
> 请扫描 02_Wiki/ 中的所有文件，找出：1）有内容矛盾的页面，2）没有被其他页面引用的孤儿页面，3）应该有但缺失的 WikiLink，4）超过 3 个月未更新且内容可能过时的页面。生成一份健康报告。

## Schema 设计（schema.md 核心内容）

`schema.md` 控制 LLM 行为，是系统最重要的文件：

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

## 工具配置说明

| 已有插件 | 作用 |
|----------|------|
| obsidian-clipper | 一键将网页存入 Obsidian，是「原始素材」的主要入口 |
| obsidian-importer | 从其他来源批量导入笔记 |
| realclaudian | 在 Obsidian 内部直接调用 Claude，是整个系统的「大脑」|
| bases 插件 | Obsidian 的数据库视图，可构建结构化查询 |
| graph view | 可视化知识连接图 |

> [!warning] 关键配置提醒
> realclaudian 目前使用的是 `haiku` 模型。对于复杂的 Ingest 操作，建议切换为 `sonnet`。

## 实施路径

```
第一步（现在）：创建文件夹结构 + schema.md + 模板文件
第二步（本周）：往 00_Inbox/ 放入 5-10 篇最近在看的文章，跑一次 Ingest
第三步（下周）：根据实际效果调整 schema.md
第四步（持续）：每天 Capture → 每周 Ingest + Lint → 知识自然积累
```

## 相关页面
- [[20260602-对比-Obsidian接入Claude的方案对比]]
- [[概念-MCP原理]]
- [[实体-realclaudian插件]]

## 来源
- AI对话《我想了解obsidian，构建知识数据库，如何与Agent结合》(claude, 2026-05-30)
- Karpathy LLM Wiki 原文：https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f
