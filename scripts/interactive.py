#!/usr/bin/env python3
"""Interactive CLI browser for GitHub trending results."""
import json, sys, io, datetime, os, subprocess, argparse
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

def load_items(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def display(items, idx=0, page_size=5):
    os.system("cls" if os.name == "nt" else "clear")
    print("=" * 60)
    print("  🔥 GitHub Trending Interactive Browser")
    print(f"  {datetime.date.today()}  |  {len(items)} repos  |  page {idx//page_size+1}")
    print("=" * 60)

    page = items[idx:idx+page_size]
    for i, r in enumerate(page):
        real_idx = idx + i
        name = r.get("full_name", "?")
        stars = r.get("stargazers_count", 0)
        lang = r.get("language") or "?"
        desc = (r.get("description") or "")[:80]
        url = r.get("html_url", "")
        marker = "👉" if i == 0 else "  "
        print(f"\n{marker} [{real_idx+1}] {name}  ⭐{stars:,}  {lang}")
        print(f"    {desc}")
        print(f"    {url}")

    print(f"\n{'─'*60}")
    print("  [n]ext  [p]rev  [o]pen  [s]earch  [q]uit  [1-5]select")
    return idx

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", help="JSON file (or auto-fetch)")
    p.add_argument("--top", type=int, default=30)
    args = p.parse_args()

    if args.input:
        items = load_items(args.input)
    else:
        import trending
        items, _, _ = trending.fetch_trending(top_n=args.top)
        items = trending.reorder_ai_first(items)

    idx = 0
    page_size = 5
    while True:
        display(items, idx, page_size)
        cmd = input("\n> ").strip().lower()

        if cmd == "n":
            idx = min(idx + page_size, max(0, len(items) - page_size))
        elif cmd == "p":
            idx = max(0, idx - page_size)
        elif cmd == "o":
            r = items[idx]
            url = r.get("html_url", "")
            if url:
                os.system(f'start {url}')
        elif cmd == "s":
            kw = input("Search keyword: ").strip()
            filtered = [r for r in items if kw.lower() in (r.get("full_name","") + (r.get("description") or "")).lower()]
            if filtered:
                items = filtered; idx = 0
            print(f"Found {len(filtered)} matches")
        elif cmd == "q":
            break
        elif cmd.isdigit():
            sel = int(cmd) - 1
            if 0 <= sel < page_size:
                r = items[idx + sel]
                url = r.get("html_url", "")
                if url:
                    os.system(f'start {url}')
        elif cmd == "":
            pass

if __name__ == "__main__":
    main()
