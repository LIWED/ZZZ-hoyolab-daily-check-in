# ZZZ HoYoLAB Local Daily Check-in

[中文](README.md)

This is a daily check-in script that runs only on your Windows PC. After one login setup, it can check in automatically at a chosen time; you do not need to open the HoYoLAB page every day.

The recommended option is **browser-session mode**. It uses its own Chromium browser profile and does not read your regular Chrome accounts, cookies, passwords, or history.

> This is an unofficial personal tool. HoYoLAB rules, pages, and login sessions may change; use it at your own risk.

## What you need

- Windows 10 or Windows 11
- Python 3.8 or newer. Run `python --version` in PowerShell to check it.
- A HoYoLAB account that is already linked to a Zenless Zone Zero game account
- For scheduled runs: your PC must be on and you must be signed in to Windows

## First-time setup: follow these four steps

Open PowerShell in the project directory. For example:

```powershell
cd 'F:\mygit\test\ZZZ Daily check-in'
```

### Step 1: Install the script and its dedicated browser

```powershell
python -m pip install -e .
python -m playwright install chromium
```

The second command downloads a dedicated Chromium browser. It may take a while the first time.

### Step 2: Sign in to your first HoYoLAB account

```powershell
python -m zzz_checkin.cli browser-setup --name account-one
```

A new browser window opens. Sign in to HoYoLAB there, then return to PowerShell and press Enter once. Closing the window means the session was saved locally.

If the page says “Invalid parameter”, update the project to the latest version and run the command again.

### Step 3: Test a check-in now

```powershell
python -m zzz_checkin.cli browser-run
```

`Check-in successful` or `Already checked in today` both mean it worked. Create the scheduled task only after this test succeeds.

### Step 4: Schedule the daily check-in

This example schedules it every day at 08:05:

```powershell
python -m zzz_checkin.cli schedule --mode browser --time 08:05
```

You can replace `08:05` with any 24-hour time, such as `19:30`. The task is named `ZZZ-HoYoLAB-Daily-Checkin`; running the command again updates the existing task instead of creating duplicates.

If your PC is off at 08:05, Windows starts a catch-up run as soon as possible after you next turn it on and sign in. A check-in that already happened that day is safely reported as already completed.

## Setting up two HoYoLAB accounts

Give every account a separate name and sign in once for each one:

```powershell
python -m zzz_checkin.cli browser-setup --name account-one
python -m zzz_checkin.cli browser-setup --name account-two
```

Then run:

```powershell
python -m zzz_checkin.cli browser-run
```

The script processes every saved browser session in sequence. `account-one` and `account-two` are only labels; choose any recognizable name using letters, numbers, `_`, and `-`.

## Troubleshooting

### The page says “Invalid parameter”

Update the project, then run `browser-setup` again for that account. It opens the same script-only browser profile and does not affect your regular Chrome profile.

### The browser is no longer signed in

HoYoLAB may require another login. Run this again for the affected account:

```powershell
python -m zzz_checkin.cli browser-setup --name account-one
```

### Network error or check-in failure

First make sure HoYoLAB opens normally in a browser. If your network cannot reach HoYoLAB directly, this script cannot bypass that network restriction. Fix the local network connection first, then run `browser-run` again.

When sharing an error, share only the `retcode` and the error text. Never share cookies, browser-profile folders, or login screenshots.

### The scheduled task did not run

The PC does not need to stay on: a missed run is retried after the next boot and Windows sign-in. If it still does not run, open Windows Task Scheduler, search for `ZZZ-HoYoLAB-Daily-Checkin`, and check **Last Run Result**.

## Cookie mode (legacy compatibility)

If you already use the old cookie configuration, these commands remain available:

```powershell
python -m zzz_checkin.cli setup
python -m zzz_checkin.cli run
python -m zzz_checkin.cli schedule --time 08:05
```

A cookie is a login credential. It can expire and must never be sent to anyone or committed to GitHub. New users should use browser-session mode instead.

## Security and local storage

- Browser sessions are stored in `%APPDATA%\ZZZLocalCheckin\browser-sessions\` and used only by the script's dedicated Chromium instance.
- This project does not read regular Chrome data, cookies, or passwords.
- Legacy cookie-mode files are encrypted locally with Windows DPAPI.
- The project contains no webhook, analytics, cloud synchronization, or cookie-upload code.
