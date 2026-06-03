---
title: "Obsidian 知识库架构"
tags: [tool, obsidian, knowledge-management, system-design]
status: complete
created: 2026-06-02
source_conversation: "我想了解obsidian，构建知识数据库.md"
aliases: [Obsidian Vault结构, 知识库文件夹结构]
---

# Obsidian 知识库架构

## 用途

基于 [[KarpathyLLMWiki思想]] 设计的 Obsidian Vault 文件夹结构，适用于与 LLM 协作的个人知识管理系统。本架构对应路径：`E:\Work2\Obsidians_database\`

## 文件夹结构

```
E:\Work2\Obsidians_database\
│
├── 00_Inbox/                # 待处理区（人类放入，LLM 清空）
│
├── 01_Sources/              # 原始素材（只读，永不修改）
│   ├── Articles/            # 文章（obsidian-clipper 剪藏）
│   ├── Papers/              # 论文 PDF 摘录
│   ├── Books/               # 书籍笔记/摘录
│   └── Videos/              # 视频笔记（YouTube 等）
│
├── 02_Wiki/                 # 核心知识库（LLM 拥有和维护）
│   ├── Concepts/            # 概念页："什么是 X"
│   ├── People/              # 人物页：研究者、思想家
│   ├── Tools/               # 工具页：软件、框架
│   ├── Projects/            # 你的项目知识
│   └── Synthesis/           # 综合分析："X 和 Y 的关系"
│
├── 03_Daily/                # 日记 & 灵感（每日快速记录）
│
├── 04_Templates/            # 页面模板（保持一致性）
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

## 核心能力

### 分区职责划分
| 区域 | 负责人 | 可变性 |
|------|--------|--------|
| 00_Inbox | 人类放入，LLM 清空 | 临时 |
| 01_Sources | 人类/工具导入 | 只读 |
| 02_Wiki | LLM 维护 | 持续演化 |
| 03_Daily | 人类 | 按日增长 |
| schema.md | 人类定义 | 手动更新 |

### Schema 规范（schema.md 内容）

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

## 已有插件基础

| 插件 | 作用 |
|------|------|
| obsidian-clipper | 一键将网页存入 Obsidian，是「原始素材」的主要入口 |
| obsidian-importer | 从其他来源批量导入笔记 |
| realclaudian | 在 Obsidian 内部直接调用 Claude，是整个系统的「大脑」 |
| bases 插件 | Obsidian 数据库视图，可构建结构化查询 |
| graph view | 可视化知识连接图 |

**注意**：realclaudian 插件默认使用 `haiku` 模型，建议对复杂 Ingest 操作切换为 `sonnet`。

## 局限性

- 需要手动维护 schema.md 以确保 LLM 行为规范
- 文件夹结构需要提前创建，Obsidian 不会自动生成
- realclaudian 的模型选择影响知识处理质量

## 相关工具

- [[ObsidianClipper]] - 网页内容捕获
- [[RealClaudian]] - Obsidian 内 Claude 插件
- [[Obsidian与Claude集成方案]] - 更广泛的集成方式

## Sources

- 原始对话：我想了解obsidian，构建知识数据库.md（2026-05-30）
- 相关思想：[[KarpathyLLMWiki思想]]
