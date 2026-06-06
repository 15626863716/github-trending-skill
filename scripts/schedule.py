#!/usr/bin/env python3
"""
Cross-platform scheduler for GitHub Trending Skill.
Supports: Windows Task Scheduler, macOS launchd, Linux cron.
Usage:
  python schedule.py --register --time "10:00" --days Mon
  python schedule.py --disable / --enable / --remove / --status
  python schedule.py --ask-next off
"""

import subprocess, argparse, sys, json, os, io, platform, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

TASK_NAME = "GitHubTrendingSkill"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TRENDING_PY = os.path.join(SCRIPT_DIR, "trending.py")
CONFIG_FILE = os.path.join(SCRIPT_DIR, "..", "schedule_config.json")
OS_NAME = platform.system()

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_config(cfg):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

def register(time_str="10:00", days="Mon"):
    python_exe = sys.executable
    cmd = f'{python_exe} "{TRENDING_PY}" --top 10 --ai-first --recommend --history --growth'
    cfg = load_config()
    cfg["time"] = time_str
    cfg["days"] = days
    cfg["ask_next"] = cfg.get("ask_next", True)
    save_config(cfg)

    if OS_NAME == "Windows":
        _register_windows(cmd, time_str, days)
    elif OS_NAME == "Darwin":
        _register_macos(cmd, time_str, days)
    else:
        _register_linux(cmd, time_str, days)

def _register_windows(cmd, time_str, days):
    ps = f"""
$tn = '{TASK_NAME}'
$action = New-ScheduledTaskAction -Execute '{sys.executable}' -Argument '{cmd}'
$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek {days} -At {time_str}
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $tn -Action $action -Trigger $trigger -Principal $principal -Force
Write-Host '[OK] Windows Task: Weekly {days} {time_str}'
"""
    subprocess.run(["powershell", "-Command", ps], timeout=30)

def _register_macos(cmd, time_str, days):
    hour, minute = time_str.split(":")
    days_map = {"Mon":1,"Tue":2,"Wed":3,"Thu":4,"Fri":5,"Sat":6,"Sun":7}
    day_num = days_map.get(days, 1)
    plist = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key><string>com.githubtrending.skill</string>
    <key>ProgramArguments</key>
    <array><string>{sys.executable}</string><string>{TRENDING_PY}</string>
    <string>--top</string><string>10</string><string>--ai-first</string>
    <string>--recommend</string><string>--history</string><string>--growth</string></array>
    <key>StartCalendarInterval</key>
    <dict><key>Hour</key><integer>{hour}</integer><key>Minute</key><integer>{minute}</integer>
    <key>Weekday</key><integer>{day_num}</integer></dict>
</dict>
</plist>"""
    plist_path = os.path.expanduser(f"~/Library/LaunchAgents/com.githubtrending.skill.plist")
    with open(plist_path, "w") as f:
        f.write(plist)
    subprocess.run(["launchctl", "load", plist_path], timeout=10)
    print(f"[OK] macOS launchd: Weekly day={day_num} {time_str}")

def _register_linux(cmd, time_str, days):
    hour, minute = time_str.split(":")
    days_map = {"Mon":1,"Tue":2,"Wed":3,"Thu":4,"Fri":5,"Sat":6,"Sun":0}
    day_num = days_map.get(days, 1)
    cron_line = f"{minute} {hour} * * {day_num} cd {SCRIPT_DIR} && {sys.executable} {TRENDING_PY} --top 10 --ai-first --recommend --history --growth\n"
    cron_path = os.path.expanduser("~/.github_trending_cron")
    with open(cron_path, "w") as f:
        f.write(cron_line)
    subprocess.run(["crontab", cron_path], timeout=10)
    print(f"[OK] Linux cron: {time_str} day={day_num}")

def disable():
    if OS_NAME == "Windows":
        subprocess.run(["powershell", "-Command", f"Disable-ScheduledTask -TaskName '{TASK_NAME}' -EA SilentlyContinue; Write-Host '[OK] Disabled'"], timeout=15)
    elif OS_NAME == "Darwin":
        subprocess.run(["launchctl", "unload", os.path.expanduser("~/Library/LaunchAgents/com.githubtrending.skill.plist")], timeout=10)
        print("[OK] Disabled")
    else:
        subprocess.run(["crontab", "-r"], timeout=10)
        print("[OK] Disabled")

def enable():
    if OS_NAME == "Windows":
        subprocess.run(["powershell", "-Command", f"Enable-ScheduledTask -TaskName '{TASK_NAME}' -EA SilentlyContinue; Write-Host '[OK] Enabled'"], timeout=15)
    elif OS_NAME == "Darwin":
        subprocess.run(["launchctl", "load", os.path.expanduser("~/Library/LaunchAgents/com.githubtrending.skill.plist")], timeout=10)
        print("[OK] Enabled")
    else:
        subprocess.run(["crontab", os.path.expanduser("~/.github_trending_cron")], timeout=10)
        print("[OK] Enabled")

def remove():
    if OS_NAME == "Windows":
        subprocess.run(["powershell", "-Command", f"Unregister-ScheduledTask -TaskName '{TASK_NAME}' -Confirm:`$false -EA SilentlyContinue; Write-Host '[OK] Removed'"], timeout=15)
    elif OS_NAME == "Darwin":
        p = os.path.expanduser("~/Library/LaunchAgents/com.githubtrending.skill.plist")
        subprocess.run(["launchctl", "unload", p], timeout=10)
        os.remove(p) if os.path.exists(p) else None
        print("[OK] Removed")
    else:
        subprocess.run(["crontab", "-r"], timeout=10)
        print("[OK] Removed")

def status():
    if OS_NAME == "Windows":
        subprocess.run(["powershell", "-Command", f"Get-ScheduledTask -TaskName '{TASK_NAME}' -EA SilentlyContinue | Select TaskName,State,Triggers | fl"], timeout=15)
    elif OS_NAME == "Darwin":
        subprocess.run(["launchctl", "list", "com.githubtrending.skill"], timeout=10)
    else:
        subprocess.run(["crontab", "-l"], timeout=10)

def set_ask_next(value):
    cfg = load_config()
    cfg["ask_next"] = value
    save_config(cfg)
    print(f"[OK] Post-run confirmation: {'ON' if value else 'OFF'}")

def show_config():
    cfg = load_config()
    print(json.dumps(cfg, ensure_ascii=False, indent=2))

def main():
    p = argparse.ArgumentParser(description="GitHub Trending Scheduler (cross-platform)")
    p.add_argument("--register", action="store_true")
    p.add_argument("--time", type=str, default="10:00")
    p.add_argument("--days", type=str, default="Mon")
    p.add_argument("--disable", action="store_true")
    p.add_argument("--enable", action="store_true")
    p.add_argument("--remove", action="store_true")
    p.add_argument("--status", action="store_true")
    p.add_argument("--ask-next", type=str, choices=["on", "off"])
    p.add_argument("--config", action="store_true")
    args = p.parse_args()

    if args.register:        register(args.time, args.days)
    elif args.disable:       disable()
    elif args.enable:        enable()
    elif args.remove:        remove()
    elif args.status:        status()
    elif args.ask_next:      set_ask_next(args.ask_next == "on")
    elif args.config:        show_config()
    else:                    p.print_help()

if __name__ == "__main__":
    main()
