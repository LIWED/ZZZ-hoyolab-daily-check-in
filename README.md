# 绝区零 HoYoLAB 本地自动签到

[English](README_EN.md)

这是一个只在你的 Windows 电脑上运行的每日签到脚本。完成一次登录设置后，脚本可在指定时间自动签到；不需要每天打开 HoYoLAB 网页。

推荐使用“浏览器会话模式”：脚本会使用自己的 Chromium 浏览器和资料目录，不会读取你日常 Chrome 的账号、Cookie、密码或历史记录。

> 非官方个人工具。HoYoLAB 的规则、页面和登录状态可能变化；请自行承担使用风险。

## 你需要准备什么

- Windows 10 或 Windows 11
- Python 3.8 或更新版本；在 PowerShell 执行 `python --version` 能看到版本号
- 一个已经绑定绝区零游戏账号的 HoYoLAB 账号
- 设置自动执行时：到签到时间电脑必须开机，且已登录 Windows

## 第一次使用：按顺序完成这 4 步

请先在 PowerShell 进入本项目文件夹，例如：

```powershell
cd 'D:\ZZZ Daily check-in'
```

### 第 1 步：安装脚本和专用浏览器

```powershell
python -m pip install -e .
python -m playwright install chromium
```

第二条命令会下载脚本专用 Chromium，第一次运行需要等待下载完成。

### 第 2 步：登录第一个 HoYoLAB 账号

```powershell
python -m zzz_checkin.cli browser-setup --name account-one
```

会打开一个新浏览器窗口。请在里面登录 HoYoLAB；登录完成后，回到 PowerShell 按一次 Enter。窗口关闭表示会话已保存在本机。

如果页面提示“参数错误”，请确认你使用的是当前项目的最新代码，然后重新执行上面的命令。

### 第 3 步：立刻测试一次签到

```powershell
python -m zzz_checkin.cli browser-run
```

看到 `签到成功` 或 `今天已经签到` 都表示正常。第一次测试成功后，才建议创建自动任务。

### 第 4 步：设置每天自动签到

下面示例会每天早上 08:05 自动执行：

```powershell
python -m zzz_checkin.cli schedule --mode browser --time 08:05
```

你可以把 `08:05` 改成任意 24 小时制时间，例如 `19:30`。任务名为 `ZZZ-HoYoLAB-Daily-Checkin`；重复运行命令会更新原来的任务，而不会创建一堆重复任务。

如果电脑在 08:05 关机，Windows 会在下次开机并登录后尽快补执行一次签到。补执行可能有短暂延迟；同一天已经签到时，脚本会显示“今天已经签到”。

## 两个 HoYoLAB 账号怎么设置

每个账号都使用不同名称，分别登录一次：

```powershell
python -m zzz_checkin.cli browser-setup --name account-one
python -m zzz_checkin.cli browser-setup --name account-two
```

之后执行：

```powershell
python -m zzz_checkin.cli browser-run
```

脚本会依次处理所有已保存的浏览器会话。这里的 `account-one`、`account-two` 只是标签，可以换成自己容易识别的英文名称；只可使用字母、数字、`_` 和 `-`。

## 常见问题

### 页面提示“参数错误”

更新到最新项目代码后，重新执行对应账号的 `browser-setup`。这会打开同一个脚本专用浏览器会话，不会影响日常 Chrome。

### 浏览器没有保持登录状态

HoYoLAB 可能会要求重新登录。对相应账号再次执行：

```powershell
python -m zzz_checkin.cli browser-setup --name account-one
```

### 提示网络错误或签到失败

先确认浏览器能够正常打开 HoYoLAB。网络环境无法直连 HoYoLAB 时，脚本也无法代替网络连接；请先解决本机网络问题，再重新执行 `browser-run`。

报错时只记录或分享 `retcode` 和错误文字，不要分享 Cookie、浏览器资料目录或登录截图。

### 到时间没有自动运行

电脑不必一直开机：错过时间后，Windows 会在下一次开机并登录后尽快补执行。若仍未运行，可在 Windows“任务计划程序”中搜索 `ZZZ-HoYoLAB-Daily-Checkin`，查看“上次运行结果”。

## 安全与本地存储

- 浏览器会话保存在 `%APPDATA%\ZZZLocalCheckin\browser-sessions\`，仅由脚本专用 Chromium 使用。
- 本项目不会读取日常 Chrome 的资料、Cookie 或密码。
- Cookie 兼容模式使用 Windows DPAPI 加密本地文件。
- 项目不包含 webhook、统计、云端同步或上传 Cookie 的代码。
