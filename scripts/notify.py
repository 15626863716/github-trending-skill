#!/usr/bin/env python3
"""
Notification pusher for GitHub Trending results.
Supports: Email (SMTP), WeChat Webhook (企业微信/Server酱), Telegram Bot.
Usage:
  python notify.py --input trending_output.txt --channel telegram
  python notify.py --channel wechat --webhook-url "https://..."
  python notify.py --channel email --to "me@mail.com"
"""

import subprocess, argparse, sys, io, json, os, smtplib, urllib.request
from email.mime.text import MIMEText
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
NOTIFY_CONFIG = os.path.join(SCRIPT_DIR, "..", "notify_config.json")

def load_notify_config():
    if os.path.exists(NOTIFY_CONFIG):
        with open(NOTIFY_CONFIG, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_notify_config(cfg):
    with open(NOTIFY_CONFIG, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

def read_content(path):
    if path and os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return ""

def notify_email(content, to_addr, smtp_server, smtp_port, user, password):
    msg = MIMEText(content, "plain", "utf-8")
    msg["Subject"] = "🔥 GitHub 本周 Trending 速递"
    msg["From"] = user
    msg["To"] = to_addr

    server = smtplib.SMTP_SSL(smtp_server, smtp_port) if smtp_port == 465 else smtplib.SMTP(smtp_server, smtp_port)
    if smtp_port != 465:
        server.starttls()
    server.login(user, password)
    server.sendmail(user, [to_addr], msg.as_string())
    server.quit()
    print("[OK] Email sent")

def notify_wechat(content, webhook_url):
    payload = json.dumps({
        "msgtype": "text",
        "text": {"content": content[:2000]}
    }).encode("utf-8")
    req = urllib.request.Request(webhook_url, data=payload, headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req)
    print("[OK] WeChat webhook sent")

def notify_telegram(content, bot_token, chat_id):
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = urllib.parse.urlencode({
        "chat_id": chat_id,
        "text": content[:4000],
        "parse_mode": "Markdown",
        "disable_web_page_preview": False,
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload)
    urllib.request.urlopen(req)
    print("[OK] Telegram sent")

def setup_config(args):
    cfg = load_notify_config()

    if args.setup_email:
        cfg["email"] = {
            "to": args.email_to,
            "smtp_server": args.smtp_server or "smtp.gmail.com",
            "smtp_port": int(args.smtp_port or 465),
            "user": args.email_user,
            "password": args.email_pass,
        }
        save_notify_config(cfg)
        print("[OK] Email config saved")
    elif args.setup_wechat:
        cfg["wechat"] = {"webhook_url": args.wechat_url}
        save_notify_config(cfg)
        print("[OK] WeChat config saved")
    elif args.setup_telegram:
        cfg["telegram"] = {"bot_token": args.tg_token, "chat_id": args.tg_chat}
        save_notify_config(cfg)
        print("[OK] Telegram config saved")
    else:
        print(json.dumps(cfg, ensure_ascii=False, indent=2))

def send(args):
    content = read_content(args.input)
    cfg = load_notify_config()

    if args.channel == "email":
        ec = cfg.get("email", {})
        notify_email(content, ec.get("to"), ec.get("smtp_server"), ec.get("smtp_port"),
                     ec.get("user"), ec.get("password"))
    elif args.channel == "wechat":
        wc = cfg.get("wechat", {})
        url = args.webhook_url or wc.get("webhook_url")
        notify_wechat(content, url)
    elif args.channel == "telegram":
        tc = cfg.get("telegram", {})
        notify_telegram(content, tc.get("bot_token"), tc.get("chat_id"))
    else:
        print(f"Unknown channel: {args.channel}")

def main():
    p = argparse.ArgumentParser(description="Notification pusher")
    p.add_argument("--channel", choices=["email","wechat","telegram"], help="Notification channel")
    p.add_argument("--input", type=str, help="Content file to send")
    p.add_argument("--webhook-url", type=str)
    # Setup flags
    p.add_argument("--setup-email", action="store_true")
    p.add_argument("--setup-wechat", action="store_true")
    p.add_argument("--setup-telegram", action="store_true")
    p.add_argument("--email-to", type=str); p.add_argument("--email-user", type=str)
    p.add_argument("--email-pass", type=str); p.add_argument("--smtp-server", type=str)
    p.add_argument("--smtp-port", type=str); p.add_argument("--wechat-url", type=str)
    p.add_argument("--tg-token", type=str); p.add_argument("--tg-chat", type=str)
    args = p.parse_args()

    if args.setup_email or args.setup_wechat or args.setup_telegram:
        setup_config(args)
    elif args.channel:
        send(args)
    else:
        p.print_help()

if __name__ == "__main__":
    main()
