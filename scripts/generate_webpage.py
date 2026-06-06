#!/usr/bin/env python3
"""
Generate tophub.today-style HTML ranking page with dark/light mode toggle.
Usage: python generate_webpage.py --input trending_raw.json --output trending.html
"""

import json, sys, io, argparse, datetime, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>GitHub Trending - {title_date}</title>
<style>
:root {{
  --bg: #f0f2f5;
  --card-bg: #ffffff;
  --text: #1a1a2e;
  --text2: #4a4a6a;
  --muted: #8888a0;
  --accent: #2563eb;
  --border: #e5e7eb;
  --tag-bg: #eff6ff;
  --tag-text: #2563eb;
  --star: #f59e0b;
  --rank-1: #f59e0b;
  --rank-2: #94a3b8;
  --rank-3: #d97706;
  --shadow: 0 2px 8px rgba(0,0,0,.06);
  --hover-shadow: 0 8px 24px rgba(0,0,0,.1);
  --btn-bg: #fff;
  --btn-active: #2563eb;
  --header-bg: linear-gradient(135deg,#2563eb,#7c3aed);
  --header-text: #fff;
}}
[data-theme="dark"] {{
  --bg: #0f172a;
  --card-bg: #1e293b;
  --text: #e2e8f0;
  --text2: #94a3b8;
  --muted: #64748b;
  --accent: #60a5fa;
  --border: #334155;
  --tag-bg: #1e3a5f;
  --tag-text: #60a5fa;
  --star: #fbbf24;
  --rank-1: #fbbf24;
  --rank-2: #94a3b8;
  --rank-3: #d97706;
  --shadow: 0 2px 8px rgba(0,0,0,.3);
  --hover-shadow: 0 8px 24px rgba(0,0,0,.5);
  --btn-bg: #1e293b;
  --btn-active: #60a5fa;
  --header-bg: linear-gradient(135deg,#1e40af,#5b21b6);
  --header-text: #e2e8f0;
}}
[data-theme="light"] {{
  --bg: #f0f2f5;
  --card-bg: #ffffff;
  --text: #1a1a2e;
  --text2: #4a4a6a;
  --muted: #8888a0;
  --accent: #2563eb;
  --border: #e5e7eb;
  --tag-bg: #eff6ff;
  --tag-text: #2563eb;
  --star: #f59e0b;
  --rank-1: #f59e0b;
  --rank-2: #94a3b8;
  --rank-3: #d97706;
  --shadow: 0 2px 8px rgba(0,0,0,.06);
  --hover-shadow: 0 8px 24px rgba(0,0,0,.1);
  --btn-bg: #fff;
  --btn-active: #2563eb;
  --header-bg: linear-gradient(135deg,#2563eb,#7c3aed);
  --header-text: #fff;
}}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family:"Inter","Segoe UI",-apple-system,sans-serif; background:var(--bg); color:var(--text); line-height:1.7; transition:background .3s,color .3s; }}
.container {{ max-width:1000px; margin:0 auto; padding:20px 16px; }}
header {{ background:var(--header-bg); color:var(--header-text); text-align:center; padding:48px 20px 32px; border-radius:0 0 24px 24px; margin-bottom:32px; position:relative; }}
header h1 {{ font-size:2rem; font-weight:800; letter-spacing:-.5px; }}
header p {{ opacity:.85; margin-top:6px; font-size:1rem; }}
.theme-toggle {{ position:absolute; top:20px; right:24px; background:rgba(255,255,255,.15); border:none; color:var(--header-text); font-size:1.4rem; cursor:pointer; width:40px; height:40px; border-radius:20px; transition:background .2s; }}
.theme-toggle:hover {{ background:rgba(255,255,255,.25); }}
.toolbar {{ display:flex; gap:8px; flex-wrap:wrap; justify-content:center; margin-bottom:24px; align-items:center; }}
.toolbar button,.toolbar select {{ padding:8px 18px; border:1px solid var(--border); border-radius:20px; background:var(--btn-bg); color:var(--text); cursor:pointer; font-size:.85rem; transition:.2s; }}
.toolbar button:hover,.toolbar button.active {{ background:var(--btn-active); color:#fff; border-color:var(--btn-active); }}
.card {{ background:var(--card-bg); border:1px solid var(--border); border-radius:14px; padding:20px 24px; margin-bottom:12px; display:flex; gap:20px; align-items:flex-start; transition:box-shadow .2s,transform .15s; box-shadow:var(--shadow); }}
.card:hover {{ box-shadow:var(--hover-shadow); transform:translateY(-2px); }}
.rank {{ font-size:1.6rem; font-weight:900; min-width:48px; text-align:center; color:var(--muted); line-height:1; }}
.rank.r1 {{ color:var(--rank-1); font-size:2rem; }}
.rank.r2 {{ color:var(--rank-2); }}
.rank.r3 {{ color:var(--rank-3); }}
.info {{ flex:1; min-width:0; }}
.info h3 {{ font-size:1.1rem; margin-bottom:6px; }}
.info h3 a {{ color:var(--accent); text-decoration:none; font-weight:700; }}
.info h3 a:hover {{ text-decoration:underline; }}
.info .desc {{ color:var(--text2); font-size:.88rem; margin-bottom:8px; line-height:1.5; }}
.meta {{ display:flex; gap:14px; align-items:center; flex-wrap:wrap; font-size:.84rem; }}
.meta .star {{ color:var(--star); font-weight:700; }}
.meta .lang {{ color:var(--muted); }}
.meta .growth {{ color:#10b981; font-weight:600; }}
.meta .change {{ font-weight:600; }}
.meta .up {{ color:#10b981; }} .meta .down {{ color:#ef4444; }} .meta .new {{ color:#8b5cf6; }}
.tag {{ padding:3px 12px; border-radius:12px; background:var(--tag-bg); color:var(--tag-text); font-size:.75rem; font-weight:500; }}
footer {{ text-align:center; padding:40px; color:var(--muted); font-size:.82rem; }}
footer a {{ color:var(--accent); }}
@media(max-width:640px){{
  .card{{ flex-direction:column; gap:10px; padding:16px; }}
  .rank{{ font-size:1.3rem; min-width:auto; }}
  header h1{{ font-size:1.5rem; }}
}}
</style>
</head>
<body>
<div class="container">
<header>
  <button class="theme-toggle" onclick="toggleTheme()" title="切换深色/浅色">🌓</button>
  <h1>🔥 GitHub Trending</h1>
  <p>{title_date} · 本周 Star 飙升 Top {top_n}</p>
</header>
<div class="toolbar">
  <button class="active" onclick="filter('all')">全部</button>
  <button onclick="filter('ai')">🤖 AI</button>
  <button onclick="filter('skill')">🧩 Skill</button>
  <button onclick="filter('agent')">🤖 Agent</button>
  <button onclick="filter('rust')">🦀 Rust</button>
  <button onclick="filter('python')">🐍 Python</button>
  <button onclick="filter('js')">📜 JS/TS</button>
  <select onchange="sortCards(this.value)" style="margin-left:auto">
    <option value="default">默认排序</option>
    <option value="stars-desc">Stars ↓</option>
    <option value="stars-asc">Stars ↑</option>
  </select>
</div>
<div id="list">{cards}</div>
<footer>Generated by <a href="https://github.com">github-trending skill</a> · Data from GitHub API</footer>
</div>
<script>
function toggleTheme(){{
  var h=document.documentElement;
  h.dataset.theme=h.dataset.theme==='dark'?'light':'dark';
}}
function filter(tag){{
  document.querySelectorAll('.card').forEach(c=>{{
    if(tag==='all'){{ c.style.display=''; return }}
    var t=c.dataset.tags||'';
    c.style.display=t.includes(tag)?'':'none';
  }});
  document.querySelectorAll('.toolbar button').forEach(b=>b.classList.remove('active'));
  event.target.classList.add('active');
}}
function sortCards(order){{
  var list=document.getElementById('list');
  var cards=Array.from(list.querySelectorAll('.card'));
  cards.sort((a,b)=>{{
    var sa=parseInt(a.dataset.stars||'0'),sb=parseInt(b.dataset.stars||'0');
    return order==='stars-asc'?sa-sb:sb-sa;
  }});
  cards.forEach(c=>list.appendChild(c));
}}
</script>
</body>
</html>"""

def build_card(i, r, tags):
    name = r.get("full_name", "?")
    stars = r.get("stargazers_count", 0)
    lang = r.get("language") or ""
    desc = (r.get("description") or "")[:150]
    url = r.get("html_url", "")
    growth = r.get("_growth_estimate")
    rc = "r1" if i == 1 else ("r2" if i == 2 else ("r3" if i == 3 else ""))

    tag_html = " ".join(f'<span class="tag">{t}</span>' for t in (tags or [])[:3])
    data_tags = ",".join((t.lower().replace("·","").strip()) for t in (tags or [])) if tags else ""

    growth_html = f'<span class="growth">📊 ~{growth}/周</span>' if growth else ""

    return f"""<div class="card" data-tags="{data_tags}" data-stars="{stars}">
<div class="rank {rc}">#{i}</div>
<div class="info">
  <h3><a href="{url}" target="_blank" rel="noopener">{name}</a></h3>
  <div class="desc">{desc}</div>
  <div class="meta">
    <span class="star">⭐ {stars:,}</span>
    {f'<span class="lang">📝 {lang}</span>' if lang else ''}
    {growth_html}
    {tag_html}
  </div>
</div>
</div>"""

def ai_tags(r):
    tags = []
    name = (r.get("full_name", "") + " " + (r.get("description") or "")).lower()
    stars = r.get("stargazers_count", 0)
    if stars > 5000: tags.append("🔥 爆款")
    elif stars > 1000: tags.append("热门")
    if any(kw in name for kw in ["ai","llm","gpt","agent","skill","codex","claude","chatgpt","openai"]): tags.append("AI")
    if "skill" in name: tags.append("Skill")
    if "agent" in name: tags.append("Agent")
    if "rust" in name: tags.append("Rust")
    if "python" in name: tags.append("Python")
    if "typescript" in name or "javascript" in name: tags.append("JS/TS")
    return tags[:5]

def generate(items, top_n=10):
    today = datetime.date.today().strftime("%Y-%m-%d")
    cards = "\n".join(build_card(i+1, r, ai_tags(r)) for i, r in enumerate(items[:top_n]))
    return HTML_TEMPLATE.format(title_date=today, top_n=top_n, cards=cards)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=str)
    p.add_argument("--output", type=str, default="trending.html")
    p.add_argument("--top", type=int, default=10)
    args = p.parse_args()

    if args.input:
        with open(args.input, encoding="utf-8") as f:
            items = json.load(f)
    else:
        items = json.load(sys.stdin)

    html = generate(items, args.top)
    out = args.output if os.path.isabs(args.output) else os.path.join(os.getcwd(), args.output)
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[OK] Generated {out}")

if __name__ == "__main__":
    main()
