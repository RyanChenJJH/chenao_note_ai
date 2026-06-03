---
title: "Karpathy LLM Wiki 思想"
tags: [concept, ai, llm, knowledge-management]
status: complete
created: 2026-06-02
source_conversation: "我想了解obsidian，构建知识数据库.md"
aliases: [卡帕西知识库思想, LLM Wiki方法论]
---

# Karpathy LLM Wiki 思想

## 定义

Andrej Karpathy 提出的一种人机协作知识库构建方法论，核心思想是将人类的「策展判断」与 LLM 的「书记维护」能力分工，大幅降低个人知识库的维护成本。

原文链接：https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f

## 为何重要

传统个人 Wiki 最大的瓶颈不是知识本身，而是**书记性工作**（更新交叉引用、标记矛盾、保持一致性）。这类工作对人类费时费力，却是 LLM 的零成本强项。Karpathy 的方法论把这一瓶颈转移给 LLM，让人类专注于更高价值的判断工作。

## 核心特性

### 人机分工原则
```
人类负责 → 判断什么值得存入（策展）
LLM 负责 → 怎么存、怎么更新、怎么连接（维护）
```

### 三层架构
```
原始素材（Raw Sources）  →  Wiki 层（LLM 维护）  →  Schema（行为规则）
    不可变                     持续演化               控制 LLM 行为
```

- **Raw Sources**：不可变的原始输入，是知识的来源
- **Wiki 层**：LLM 持续维护，随时间演化的知识结构
- **Schema**：行为规则文件，控制 LLM 如何组织和更新知识

### 笔记原子化
- 每个概念一个文件
- 强调连接而非层级
- 用自然语言而非标签/分类来表达关系

## LLM 对知识的本质理解

Karpathy 认为 LLM 本质上是「压缩了大量人类知识的文本预测器」，因此最适合做知识的整理、归纳和连接工作，而不是知识的创造和判断。

## 相关概念

- [[Obsidian知识库架构]] - 实现该思想的具体文件结构
- [[Obsidian与Claude集成方案]] - 工具层面的落地实现
- [[知识迭代系统操作流程]] - Ingest/Lint 等具体操作

## 相关人物

- [[AndrejKarpathy]] - 提出者，前 OpenAI 研究员、特斯拉 AI 总监

## Sources

- 原始对话：我想了解obsidian，构建知识数据库.md（2026-05-30）
- Karpathy 原文：https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f
