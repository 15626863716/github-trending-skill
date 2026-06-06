#!/usr/bin/env python3
"""Notifier implementations: email, wechat, telegram."""
from . import BaseNotifier, register_notifier
import smtplib, urllib.request, json
from email.mime.text import MIMEText

@register_notifier
class EmailNotifier(BaseNotifier):
    name = "email"
    def send(self, content, to="", smtp_server="smtp.gmail.com", smtp_port=465,
             user="", password=""):
        msg = MIMEText(content, "plain", "utf-8")
        msg["Subject"] = "🔥 GitHub Trending"
        msg["From"], msg["To"] = user, to
        s = smtplib.SMTP_SSL(smtp_server, smtp_port)
        s.login(user, password); s.sendmail(user, [to], msg.as_string()); s.quit()
        return "Email sent"

@register_notifier
class WechatNotifier(BaseNotifier):
    name = "wechat"
    def send(self, content, webhook_url=""):
        data = json.dumps({"msgtype":"text","text":{"content": content[:2000]}}).encode()
        urllib.request.urlopen(urllib.request.Request(webhook_url, data=data, headers={"Content-Type":"application/json"}), timeout=10)
        return "WeChat sent"

@register_notifier
class TelegramNotifier(BaseNotifier):
    name = "telegram"
    def send(self, content, bot_token="", chat_id=""):
        import urllib.parse
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        data = urllib.parse.urlencode({"chat_id":chat_id,"text":content[:4000],"parse_mode":"Markdown"}).encode()
        urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=10)
        return "Telegram sent"
