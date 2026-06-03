---
title: "Obsidian 与 Claude 集成方案"
tags: [synthesis, obsidian, claude, ai, integration]
status: complete
created: 2026-06-02
source_conversation: "我想了解obsidian，构建知识数据库.md"
aliases: [Obsidian Claude工作流, AI知识库集成]
---

# Obsidian 与 Claude 集成方案

## 问题

如何将 Obsidian 知识库与 Claude AI 结合，实现自动化知识管理？

## 分析

### 可选集成方式对比

| 方案 | 说明 | 适用场景 |
|------|------|----------|
| **Obsidian + MCP** | 通过 MCP Server 让 Claude 直接读写 Vault | Claude Desktop/Claude Code 用户 |
| **Local RAG** | 用 Ollama/嵌入模型索引 `.md` 文件，Claude 查询 | 追求本地化、隐私保护 |
| **Claude Projects** | 把核心笔记上传为 Project Knowledge | 快速上手，无需额外配置 |
| **Smart Connections 插件** | Obsidian 内置语义搜索 | 纯 Obsidian 内部使用 |
| **realclaudian 插件** | 在 Obsidian 内部直接调用 Claude | 目前最直接的方式 |

### Claude Code 与 realclaudian 的分工

**realclaudian 适合：**
- 日常 Ingest（处理新收集的内容）
- 快速问答并保存洞察
- 周期性 Lint 检查

**Claude Code 适合：**
- 批量重构（重命名 Wiki 页面并自动更新所有引用）
- 跨文件分析（分析整个知识库的主题分布）
- 导入处理（将 PDF/EPUB 批量转换为 Source 格式）
- 自动化脚本（写 PowerShell 脚本定期触发 Lint）

## 结论

推荐使用 **realclaudian 插件 + Claude Code** 的双轨方案：
- realclaudian 处理日常轻量任务（模型建议改为 `sonnet`）
- Claude Code 处理复杂批量操作和系统级维护

这两者配合 [[Obsidian知识库架构]] 中的文件夹结构和 schema.md 规范，形成完整的 AI 辅助知识管理系统。

## 待解问题

- MCP Server 方案的具体配置步骤
- Local RAG 的嵌入模型选型（中文优化？）
- realclaudian 与 Claude Code MCP 是否可以直接共享 Vault 写权限

## 相关概念

- [[KarpathyLLMWiki思想]] - 整体方法论基础
- [[Obsidian知识库架构]] - 具体文件结构实现
- [[知识迭代系统操作流程]] - 基于此集成的标准操作

## Sources

- 原始对话：我想了解obsidian，构建知识数据库.md（2026-05-30）
