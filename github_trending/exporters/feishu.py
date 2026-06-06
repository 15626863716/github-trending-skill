#!/usr/bin/env python3
"""Feishu/Lark exporter."""
from ..exporters import BaseExporter, register_exporter
import urllib.request, json, datetime

@register_exporter
class FeishuExporter(BaseExporter):
    name = "feishu"
    
    def export(self, items, output_path=None, webhook_url="", top_n=10):
        if not webhook_url:
            raise ValueError("webhook_url required")
        elements = [
            {"tag": "div", "text": {"tag": "lark_md", "content": f"**🔥 GitHub Trending Top {top_n}**\n{datetime.date.today()}"}},
            {"tag": "hr"}
        ]
        for i, r in enumerate(items[:top_n]):
            elements.append({"tag": "div", "text": {"tag": "lark_md",
                "content": f"**{i+1}. [{r.get('full_name','')}]({r.get('html_url','')})**  STAR:{r.get('stargazers_count',0)}\n{(r.get('description') or '')[:80]}"}})
        body = json.dumps({"msg_type":"interactive","card":{"header":{"title":{"tag":"plain_text","content":"🔥 GitHub Trending"}},"elements":elements}}).encode()
        urllib.request.Request(webhook_url, data=body, headers={"Content-Type":"application/json"})
        urllib.request.urlopen(urllib.request.Request(webhook_url, data=body, headers={"Content-Type":"application/json"}), timeout=10)
        return f"Sent {min(len(items), top_n)} to Feishu"
