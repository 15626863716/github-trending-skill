#!/usr/bin/env python3
"""Export trending results to Notion database via API."""
import json, sys, io, argparse, os, urllib.request, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

NOTION_API = "https://api.notion.com/v1/pages"

def export_notion(items, api_key, database_id):
    for r in items[:20]:
        body = json.dumps({
            "parent": {"database_id": database_id},
            "properties": {
                "Name": {"title": [{"text": {"content": r.get("full_name","")}}]},
                "Stars": {"number": r.get("stargazers_count", 0)},
                "Language": {"rich_text": [{"text": {"content": r.get("language","") or ""}}]},
                "Description": {"rich_text": [{"text": {"content": (r.get("description") or "")[:200]}}]},
                "URL": {"url": r.get("html_url","")},
            }
        }).encode("utf-8")

        req = urllib.request.Request(NOTION_API, data=body, headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28",
        })
        try:
            urllib.request.urlopen(req)
            print(f"  [OK] {r.get('full_name')}")
        except Exception as e:
            print(f"  [FAIL] {r.get('full_name')}: {e}")

    print(f"\n[DONE] Exported {min(len(items),20)} repos to Notion")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--api-key", required=True)
    p.add_argument("--database-id", required=True)
    args = p.parse_args()
    with open(args.input, encoding="utf-8") as f: items = json.load(f)
    export_notion(items, args.api_key, args.database_id)

if __name__ == "__main__": main()
