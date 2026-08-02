# Bugs and Limitations

- HoYoLAB 接口或 Cookie 规则变动会导致签到失败；运行 `setup` 重新保存有效 Cookie。
- 当前受控测试环境无法调用 Windows DPAPI（用户配置文件不可用），因此 DPAPI 的实际加解密需在你的正常 Windows 登录会话中验证。
- 已移除 `pywin32` 依赖；其 DLL 损坏或不兼容不再影响本工具。
- 0.1.0 初版 `setup` 使用 `input()` 导致 Cookie 回显；已改用 `getpass` 隐藏输入。
- 初版自定义 User-Agent 可能触发 HoYoLAB 拒绝；已改为浏览器式 User-Agent，仍可通过 `ZZZ_USER_AGENT` 覆盖。
- 初版遗漏 ZZZ 请求所需标头和 JSON 请求体，导致接口返回 `retcode=-500001`；已补齐。
- 多账号按顺序请求，避免并发请求触发接口限流；单个账号失败会单独报告。
- 浏览器会话模式需要下载 Playwright Chromium；HoYoLAB 强制登出后需手动重新登录该专用会话。
- 当前 Conda Python 3.8 仅能安装 Playwright 1.48；依赖已固定到兼容版本。
- 测试环境自动加载的旧版 pytest 插件会卡住；测试命令使用 `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`。
- 浏览器会话模式初版打开的签到页链接未带 `act_id`，页面会提示“参数错误”；现已改用含活动参数的官方签到页链接。
- 初版 README 将浏览器模式与 Cookie 模式并列，初学者容易误用 Cookie；现已将浏览器会话模式设为主教程，Cookie 模式仅保留兼容说明。
- 初版计划任务在电脑关机时会直接错过当日签到；现已启用 Windows Task Scheduler 的 `StartWhenAvailable` 补执行设置，实际执行仍需电脑开机并登录 Windows。
- README 之前仅提供中文，不方便英文使用者；现提供 `README_EN.md`，内容与中文主教程保持一致。
