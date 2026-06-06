#!/usr/bin/env python3
"""Interactive CLI browser for GitHub Trending results — uses OOP engine."""
import json, sys, os, subprocess, argparse
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PKG_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(PKG_DIR))

def display(items, idx, page_size=5):
    os.system("cls" if os.name=="nt" else "clear")
    print("="*60); print("  GitHub Trending Browser")
    print(f"  {len(items)} repos  |  page {idx//page_size+1}"); print("="*60)
    page = items[idx:idx+page_size]
    for i, r in enumerate(page):
        ri = idx+i; name = r.get("full_name","?"); stars = r.get("stargazers_count",0)
        lang = r.get("language") or "?"; desc = (r.get("description") or "")[:80]
        url = r.get("html_url",""); mk = "👉" if i==0 else "  "
        print(f"\n{mk} [{ri+1}] {name}  STAR:{stars:,}  {lang}\n    {desc}\n    {url}")
    print(f"\n{'─'*60}\n  [n]ext [p]rev [o]pen [s]earch [q]uit [1-5]select")

def main():
    p = argparse.ArgumentParser(); p.add_argument("--input"); p.add_argument("--top",type=int,default=30); p.add_argument("--source",default="github")
    args = p.parse_args()
    if args.input and Path(args.input).exists():
        items = json.loads(Path(args.input).read_text(encoding="utf-8"))
    else:
        from github_trending import TrendingEngine
        e = TrendingEngine(); items, _, _ = e.fetch(source=args.source, top_n=args.top)
        from github_trending.filters import AIFilter; items = AIFilter().apply(items)

    idx, ps = 0, 5
    while True:
        display(items, idx, ps)
        cmd = input("\n> ").strip().lower()
        if cmd=="n": idx=min(idx+ps, max(0,len(items)-ps))
        elif cmd=="p": idx=max(0,idx-ps)
        elif cmd=="o":
            url = items[idx].get("html_url","")
            if url: os.system("start "+url)
        elif cmd=="s":
            kw = input("Search: ").strip()
            f = [r for r in items if kw.lower() in (r.get("full_name","")+(r.get("description") or "")).lower()]
            if f: items, idx = f, 0
        elif cmd=="q": break
        elif cmd.isdigit() and 1<=int(cmd)<=ps:
            url = items[idx+int(cmd)-1].get("html_url","")
            if url: os.system("start "+url)

if __name__=="__main__": main()
