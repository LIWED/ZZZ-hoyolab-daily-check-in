# Changelog

## 0.1.0 - 2026-08-01

- 新增本地加密 Cookie 存储与 ZZZ 签到客户端。
- 新增 `setup`、`run`、`schedule` 命令和每日任务支持。
- 移除 `pywin32`，改用 Windows 原生 DPAPI 调用，避免 Conda DLL 依赖问题。
- `setup` 改为隐藏 Cookie 输入，避免终端回显凭证。
- 签到请求改用浏览器式 User-Agent，并显示 HoYoLAB retcode 以便诊断拒绝原因。
- 补齐 ZZZ 签到接口所需的 `x-rpc-signgame`、语言标头与 JSON 请求体。
- 新增具名多账号配置和批量签到支持。
- 新增 Playwright 独立浏览器会话模式：首次手动登录，后续自动复用会话签到。
- 修复浏览器会话模式打开签到页时遗漏 `act_id` 参数，导致页面提示“参数错误”。
- 重写 README：以浏览器会话模式为主线，补充首次安装、双账号、计划任务和常见问题的操作说明。
- 计划任务新增 `StartWhenAvailable`：电脑关机错过签到时间后，会在下次开机并登录时尽快补执行。
- 新增英文 README，并在中英文说明之间提供互相跳转链接。
