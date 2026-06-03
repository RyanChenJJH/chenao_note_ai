---
标题: 流程-解决ClaudeDesktop弹出CLI终端窗口
类型: 流程
领域: 技术沉淀
aliases: []
tags: [流程, Claude, ClaudeDesktop, Cowork, Windows, 排错]
重要度: 中
状态: 草稿
来源: ["AI对话《我再claude桌面端对话时，当claude回复或者处理中是，总是会弹出clau…》(claude, 2026-06-01)"]
创建日期: 2026-06-02
更新日期: 2026-06-02
---

> [!note] 这个流程干什么用
> 解决 Windows 上 Claude Desktop 3p 版（API Key 版）在对话/处理中时不断弹出黑色 CLI 终端窗口的问题。

## 根本原因

弹窗并非真正的 Claude CLI，而是 **Claude Desktop 3p（API Key 版）内置的 Cowork 功能**在后台调起 Claude Code CLI（node.exe）执行任务时产生的子进程窗口。Windows 上该子进程默认会带一个真实的 console 窗口，因此每次 Claude「处理中」就会弹出黑框。

关键诊断文件：
- 主配置：`%LOCALAPPDATA%\Claude\claude_desktop_config.json`（1p 版，无 Cowork）
- 3p 版目录：`%LOCALAPPDATA%\Claude-3p\`
- Cowork 标志文件：`C:\Users\{用户名}\AppData\Local\Claude-3p\cowork-enabled-cli-ops.json`（存在即表示 Cowork 已启用）
- 沙箱设置项：`lastSeenRequireCoworkFullVmSandbox`（值为 null 表示未设置，走默认弹窗路径）

## 前置条件 / 所需工具
- Windows 系统，已安装 Claude Desktop 3p（API Key 版）
- 能访问 Claude Desktop 的 Settings 界面，或能操作本地 AppData 文件

## 步骤（按推荐顺序选一个方案执行）

### 方案 ① 开启 Cowork 沙箱模式（最干净，推荐）
1. 打开 Claude Desktop
2. 进入 `Settings`（设置）
3. 找到 **Cowork** 或 **Developer / Advanced** 一栏
4. 启用 **"Run in Sandbox" / "Full VM Sandbox"**
5. 重启 Claude Desktop，确认弹窗消失

> [!tip] 说明
> 开启后 CLI 在隔离环境里运行，宿主机不再弹终端。`lastSeenRequireCoworkFullVmSandbox` 从 null 变为已设置值即为生效。

### 方案 ② 关闭 Cowork 的 CLI 操作
1. 在 Claude Desktop 设置里关闭 Cowork / Local agent mode；
   **或**：退出 Claude Desktop，然后删除或重命名以下文件，再重新启动：
   ```
   C:\Users\{用户名}\AppData\Local\Claude-3p\cowork-enabled-cli-ops.json
   ```

### 方案 ③ 改用 1p 版（Claude.ai 版）
1. 直接使用 `%LOCALAPPDATA%\Claude` 目录下的 **1p 版** Claude Desktop（`deploymentMode: 1p`）
2. 该版本没有 Cowork，不会弹终端

> [!tip] 适用场景
> 如果只需要聊天或使用 Connectors、不需要本地 agent 能力（git、文件操作、跑命令），1p 版完全够用。

### 方案 ④ 妥协方案（治标）
1. 在任务栏右键 Claude 关联的 cmd 窗口 → 属性 → 默认设为「最小化启动」
2. 窗口还是会弹，但以最小化状态出现，视觉干扰更小

## 完成标准（done 的检查清单）
- [ ] 与 Claude Desktop 对话/让其处理任务时，不再弹出黑色 CLI 终端窗口
- [ ] 方案 ① 时：Settings 中沙箱选项已勾选，`lastSeenRequireCoworkFullVmSandbox` 值不为 null

---

> [!warning] 避坑提醒
> 3p 版与 1p 版是**两个独立安装**，分别位于 `%LOCALAPPDATA%\Claude-3p` 和 `%LOCALAPPDATA%\Claude`，配置互不影响。排查时注意区分，别改错了目录。

## 来源
- AI对话《我再claude桌面端对话时，当claude回复或者处理中是，总是会弹出clau…》(claude, 2026-06-01)
