---
标题: 对比-Obsidian接入Claude的方案对比
类型: 对比
领域: 技术沉淀
aliases: []
tags: [Obsidian, Claude, MCP, RAG, 知识管理]
重要度: 中
候选项: [Obsidian MCP, Local RAG, Claude Projects, Smart Connections]
信息源评级: 一般
状态: 草稿
来源: ["AI对话《我想了解obsidian，构建知识数据库，如何与Agent结合》(claude, 2026-05-30)"]
创建日期: 2026-06-02
更新日期: 2026-06-02
---

> [!note] 结论 / 我的选择
> 四种方案各有定位：MCP 方案让 Claude 直接读写 Vault、能力最强但需要配置；realclaudian 插件（Local RAG 路线之一）适合 Obsidian 内直接调用；Claude Projects 最轻量无需部署；Smart Connections 在 Obsidian 内置语义搜索、不依赖外部 Claude API。

## 候选项
- **Obsidian + MCP**：[[概念-MCP原理]] — 通过 MCP Server 让 Claude 直接读写 Vault
- **Local RAG**：[[实体-Ollama]] — 用 Ollama/嵌入模型索引 `.md` 文件，Claude 查询
- **Claude Projects**：[[实体-Claude Projects]] — 把核心笔记上传为 Project Knowledge
- **Smart Connections 插件**：[[实体-Smart Connections插件]] — Obsidian 内置语义搜索

## 对比维度矩阵

| 维度 | Obsidian + MCP | Local RAG (Ollama) | Claude Projects | Smart Connections 插件 |
|---|---|---|---|---|
| Claude 读写 Vault | 直接读写 | 查询索引，不直接写 | 上传后只读 | 仅 Obsidian 内搜索 |
| 部署复杂度 | 中（需配置 MCP Server） | 高（需本地模型） | 低（直接上传） | 低（插件安装） |
| 实时性 | 实时 | 索引有延迟 | 手动更新 | 实时 |
| 隐私 | 本地 | 完全本地 | 上传到 Anthropic | 完全本地 |
| 适合场景 | 需要 Claude 自动创建/修改笔记 | 大规模语义检索 | 轻量参考查询 | Obsidian 内快速语义搜索 |
| 费用 | Claude API 费用 | 本地免费 | Claude 订阅 | 付费插件 |

## 分场景建议
- 如果想让 Claude 自动 Ingest 并维护知识库（Karpathy 方案）→ 选 **Obsidian + MCP** 或 **realclaudian 插件**
- 如果知识库很大、需要大规模语义检索且担心隐私 → 选 **Local RAG**
- 如果只是偶尔参考、不想部署任何东西 → 选 **Claude Projects**
- 如果只需要在 Obsidian 内部搜索关联笔记、不依赖外部 AI → 选 **Smart Connections**

## 相关页面 / 来源
- [[20260602-概念-Karpathy LLM Wiki知识库系统设计]]
- [[概念-MCP原理]]
- AI对话《我想了解obsidian，构建知识数据库，如何与Agent结合》(claude, 2026-05-30)
