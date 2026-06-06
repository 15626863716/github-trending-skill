#!/usr/bin/env python3
"""Export trending results to Feishu/Lark via bot webhook."""
import json, sys, io, argparse, urllib.request, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

def export_feishu(items, webhook_url, top_n=10):
    """Send as Feishu interactive card message."""
    elements = [
        {"tag": "div", "text": {"tag": "lark_md", "content": f"**🔥 GitHub Trending Top {top_n}**\n{datetime.date.today()}"}},
        {"tag": "hr"},
    ]
    for i, r in enumerate(items[:top_n]):
        stars = r.get("stargazers_count", 0)
        name = r.get("full_name", "")
        desc = (r.get("description") or "N/A")[:80]
        url = r.get("html_url", "")
        elements.append({
            "tag": "div",
            "text": {"tag": "lark_md", "content": f"**{i+1}. [{name}]({url})**  ⭐{stars}\n{desc}"}
        })

    body = json.dumps({"msg_type": "interactive", "card": {
        "header": {"title": {"tag": "plain_text", "content": "🔥 GitHub Trending Weekly"}},
        "elements": elements,
    }}).encode("utf-8")

    req = urllib.request.Request(webhook_url, data=body, headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req)
    print(f"[OK] Sent {min(len(items), top_n)} repos to Feishu")

def main():
    p = argparse.ArgumentParser(); p.add_argument("--input", required=True); p.add_argument("--webhook", required=True); p.add_argument("--top", type=int, default=10)
    args = p.parse_args()
    with open(args.input, encoding="utf-8") as f: items = json.load(f)
    export_feishu(items, args.webhook, args.top)

if __name__ == "__main__": main()
