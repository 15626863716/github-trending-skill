#!/usr/bin/env python3
"""Notion exporter."""
from ..exporters import BaseExporter, register_exporter
import urllib.request, json

NOTION_API = "https://api.notion.com/v1/pages"

@register_exporter
class NotionExporter(BaseExporter):
    name = "notion"
    
    def export(self, items, output_path=None, api_key="", database_id="", top_n=20):
        if not api_key or not database_id:
            raise ValueError("Notion API key and database ID required")
        for r in items[:top_n]:
            body = json.dumps({
                "parent": {"database_id": database_id},
                "properties": {
                    "Name": {"title": [{"text": {"content": r.get("full_name","")}}]},
                    "Stars": {"number": r.get("stargazers_count",0)},
                    "Language": {"rich_text": [{"text": {"content": r.get("language","") or ""}}]},
                    "Description": {"rich_text": [{"text": {"content": (r.get("description") or "")[:200]}}]},
                    "URL": {"url": r.get("html_url","")},
                }
            }).encode("utf-8")
            req = urllib.request.Request(NOTION_API, data=body, headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Notion-Version": "2022-06-28"
            })
            urllib.request.urlopen(req, timeout=10)
        return f"Exported {min(len(items), top_n)} to Notion"
