# AI 对话档案工具 -- 项目架构

**来源对话**：2026-06-01，session `019e826c-c296-7622-b8b9-7b2e9e06841a`

## 一句话定义

本地运行的网页小工具，把 Claude Code 和 Codex CLI 的对话记录（本地 `.jsonl`），按轮次挑选、导出成 Markdown，存进 Obsidian。

## 技术选型

- 后端：纯 Node（`node:http`，零框架依赖）
- 前端：React + Vite + Tailwind + shadcn/ui
- 通信：Vite 代理 `/api` → `127.0.0.1:8787`

## 目录与模块职责

```
server/
  ├─ scanner.ts      扫描 ~/.claude/projects/ 和 ~/.codex/sessions/
  ├─ parser/
  │    ├─ claude.ts  解析 Claude jsonl
  │    ├─ codex.ts   解析 Codex jsonl
  │    └─ rounds.ts  NormalizedMessage → Round（一次真人提问 + 后续AI回复）
  ├─ exporter.ts     选中块 → 带 front matter 的 .md
  ├─ manifest.ts     已导出索引读写 + 状态推导
  ├─ ai/tidy.ts      AI整理占位（拼接口，usedAi:false 降级）
  └─ http/routes/    sources / sessions / export / config（共6路由）

web/
  ├─ Cover.tsx       封面页（GlowOrb 呼吸光晕 + 视差 + CTA）
  └─ AppShell.tsx    两栏主界面
       ├─ 左栏：源分类Tab + 范围筛选 + 日期分组列表
       └─ 右栏：分轮阅读 + 勾选块 + 导出
```

## 数据流

1. **扫描**：scanner 递归扫两个目录，输出 Session 清单（id、source、title、day、turnCount、exported）
2. **解析**：前端点某 session → `GET /api/sessions/:id` → parser 读 jsonl → 过滤噪声 → 按时间戳排序 → 分轮
3. **导出**：用户勾块 → `POST /api/export` → exporter 生成 .md → 写入 Obsidian 目录 → manifest 回写状态

## 关键设计决策：Parser 层抽象

两种 jsonl 格式的差异全部在 parser 层屏蔽，上层代码统一处理 `NormalizedMessage`：

| 格式 | 噪声类型 | 处理方式 |
|------|----------|----------|
| Claude | `type:user/assistant`、thinking 噪声、tool_result 回流 | claude.ts 过滤 |
| Codex | `developer`/`environment_context` 哨音、`response_item` 配对 | codex.ts 过滤 |

## 视觉风格

**晨雾 Sage Mist**：雾白底 `#F5F5F0` + 静谧青 `#0891B2`，字体 Lora/Raleway + Noto SC，鼠标视差柔和微动效，封面有呼吸光晕。整体安静、克制、不抢眼。
