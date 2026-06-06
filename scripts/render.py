#!/usr/bin/env python3
"""
Standalone renderer — output trending results in various styles.
Can be used independently: python render.py --style card < trending_raw.json
"""

import json, sys, io, argparse, datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

STYLES = {
    "minimal":    "{i}. {name} ⭐{stars} — {desc}",
    "verbose":    "#{i}  {name}\n   ⭐ {stars} | {lang} | {forks} forks\n   {desc}\n   {url}\n",
    "card":       "┌─ #{i}  {name}\n├ ⭐ {stars}  🍴 {forks}  📝 {lang}\n├ {desc}\n└ {url}\n",
    "markdown":   "| {i} | [{name}]({url}) | ⭐{stars} | {lang} | {desc} |",
    "json":       None,  # handled separately
}

def render_json(items, top_n=10):
    """Compact JSON with only essential fields — minimal tokens."""
    compact = []
    for r in items[:top_n]:
        compact.append({
            "n": r.get("full_name"),
            "s": r.get("stargazers_count"),
            "d": (r.get("description") or "")[:80],
            "l": r.get("language"),
        })
    return json.dumps(compact, ensure_ascii=False)

def render_style(items, style="minimal", top_n=10):
    tmpl = STYLES.get(style, STYLES["minimal"])
    lines = []
    for i, r in enumerate(items[:top_n]):
        line = tmpl.format(
            i=i+1,
            name=r.get("full_name", "?"),
            stars=r.get("stargazers_count", 0),
            lang=r.get("language") or "?",
            forks=r.get("forks_count", 0),
            desc=(r.get("description") or "N/A")[:120],
            url=r.get("html_url", ""),
        )
        lines.append(line)
    return "\n".join(lines)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--style", default="minimal", choices=list(STYLES.keys()))
    p.add_argument("--top", type=int, default=10)
    p.add_argument("--input", type=str, help="JSON file to read (default: stdin)")
    args = p.parse_args()

    if args.input:
        with open(args.input, encoding="utf-8") as f:
            items = json.load(f)
    else:
        items = json.load(sys.stdin)

    if args.style == "json":
        print(render_json(items, args.top))
    else:
        print(render_style(items, args.style, args.top))

if __name__ == "__main__":
    main()
