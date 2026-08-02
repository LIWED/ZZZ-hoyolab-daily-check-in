# README 小白教程重写 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将 README 改为可直接照做的 Windows 小白使用教程。

**Architecture:** 只修改文档；以浏览器会话模式作为主流程，Cookie 模式保留为兼容说明。所有命令均从当前 CLI 验证。

**Tech Stack:** Markdown、PowerShell、Python CLI。

## Global Constraints

- 不修改脚本功能。
- 不要求用户公开 Cookie。
- 不添加云端或上传功能。

---

### Task 1: 重写面向小白的 README

**Files:**
- Modify: `README.md`
- Modify: `docs/PROJECT.md`
- Modify: `docs/CHANGELOG.md`
- Modify: `docs/BUGS.md`

- [ ] **Step 1: 验证现有命令**

Run: `python -m zzz_checkin.cli --help`
Expected: 显示 `browser-setup`、`browser-run` 与 `schedule`。

- [ ] **Step 2: 重写 README**

按“准备条件、安装、登录、测试、定时、多账号、常见问题、Cookie 兼容模式、安全说明”排列内容。

- [ ] **Step 3: 更新项目记录**

在项目状态、更新日志和问题记录中说明本次仅改进使用文档。

- [ ] **Step 4: 验证文档命令与 CLI 一致**

Run: `python -m zzz_checkin.cli --help`
Expected: README 中涉及的每个命令均存在。
