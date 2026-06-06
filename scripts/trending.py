#!/usr/bin/env python3
"""
GitHub Trending CLI - Core Engine
==================================
Full-featured GitHub trending query engine with 25+ capabilities.
"""

import urllib.request, urllib.error, json, sys, io, datetime, re, argparse, os, hashlib, time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
HISTORY_FILE = os.path.join(SCRIPT_DIR, "..", "trending_history.json")
CACHE_DIR = os.path.join(SCRIPT_DIR, "..", ".cache")
STATE_FILE = os.path.join(SCRIPT_DIR, "..", ".last_check.json")
CACHE_TTL = 1800  # 30 min cache

# ── persona presets ──────────────────────────────────────────────
PERSONAS = {
    "default":  {"prefix": "", "suffix": "", "tone": "neutral"},
    "活泼":      {"prefix": "🎉 嘿！来看看这周GitHub上大家疯狂打星的宝藏项目吧～", "suffix": "💫 是不是超棒的！快去fork一个玩起来吧～", "tone": "lively"},
    "御姐":      {"prefix": "嗯哼～本周GitHub上值得关注的项目，我已为你整理好了。", "suffix": "好好看看，别浪费我一番心意。", "tone": "mature"},
    "青年":      {"prefix": "老铁，这周GitHub上最火的项目来了，速看！", "suffix": "冲就完了，别磨叽！", "tone": "youth"},
    "中二":      {"prefix": "⚡吾之眷属啊，这周的GitHub圣域又涌现了一批值得膜拜的代码神器...", "suffix": "——以上，便是本周被星光选中的代码之书。", "tone": "chuunibyou"},
    "猫娘":      {"prefix": "喵～主人主人！这周的GitHub热点小喵帮你整理好啦 nya～", "suffix": "喵～主人满意的话要给小喵一个star哦 nya～", "tone": "nekogirl"},
    "毒舌":      {"prefix": "啧，这周的GitHub也就这点能看了，勉强给你列一下吧。", "suffix": "就这？你确定要全看完？时间多的话当我没说。", "tone": "sarcastic"},
    "极简":      {"prefix": "", "suffix": "", "tone": "minimal"},
    "token_saver": {"prefix": "", "suffix": "", "tone": "minimal", "compact": True},
}

AI_KEYWORDS = [
    "ai", "llm", "gpt", "agent", "skill", "codex", "claude", "chatgpt", "openai",
    "langchain", "rag", "vector", "embedding", "transformer", "diffusion",
    "stable-diffusion", "midjourney", "prompt", "fine-tune", "llama", "mistral",
    "gemini", "copilot", "cursor", "windsurf", "mcp", "tool", "automation",
    "neural", "deep-learning", "machine-learning", "nlp", "cv",
    "token", "context", "inference", "sft", "rlhf", "dpo",
]

DISPLAY_TEMPLATES = {
    "compact":  "{i}. {name} STAR:{stars} | {desc}",
    "bullet":   "- **{name}** STAR:{stars}\n  {desc}\n  {url}",
    "card":     "┌─ #{i} ──────────────────────────────────\n│ {name}\n│ STAR:{stars} | {lang}\n│ {desc}\n│ {url}\n└{sep}",
    "table":    "| #{i} | {name} | {stars} | {lang} | {desc} |",
    "markdown": "| #{i} | [{name}]({url}) | STAR:{stars} | {lang} | {desc} |",
}

TOPIC_CLUSTERS = {
    "🤖 AI/LLM":        ["ai","llm","gpt","agent","langchain","rag","transformer","diffusion","stable-diffusion","llama","mistral","gemini","openai","claude","copilot","prompt","fine-tune"],
    "🛠 开发工具":       ["cli","tool","sdk","api","framework","library","plugin","extension","vscode","ide","debug","profiler","bundler"],
    "🌐 前端/UI":        ["frontend","ui","react","vue","angular","svelte","css","tailwind","component","design","animation","canvas","svg"],
    "⚙️ 后端/ infra":    ["server","api","database","cache","queue","proxy","gateway","kubernetes","docker","terraform","devops","ci","cd"],
    "🔐 安全":           ["security","vulnerability","exploit","crypto","auth","oauth","jwt","ssl","firewall","pentest"],
    "📊 数据/分析":      ["data","analytics","sql","etl","pipeline","visualization","dashboard","metrics","monitoring"],
    "🎮 游戏/图形":      ["game","engine","graphics","opengl","vulkan","webgl","three","unity","unreal","shader"],
    "📚 学习/教程":      ["tutorial","learn","course","book","awesome","guide","cheatsheet","example","demo","starter"],
    "🦀 Rust 生态":      ["rust","cargo","wasm","tokio","actix","bevy"],
    "🐍 Python 生态":    ["python","pypi","django","flask","fastapi","pytorch","tensorflow","jupyter","pandas","numpy"],
}

# ═══════════════════════ Core Query ═══════════════════════

def _cache_get(key):
    os.makedirs(CACHE_DIR, exist_ok=True)
    path = os.path.join(CACHE_DIR, hashlib.md5(key.encode()).hexdigest() + ".json")
    if os.path.exists(path) and time.time() - os.path.getmtime(path) < CACHE_TTL:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None

def _cache_set(key, data):
    os.makedirs(CACHE_DIR, exist_ok=True)
    path = os.path.join(CACHE_DIR, hashlib.md5(key.encode()).hexdigest() + ".json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)

def fetch_trending(days=7, top_n=10, sort_order="desc", query_extra="", lang=None, source="github"):
    """Fetch trending repos from GitHub/GitLab/Gitee API with caching."""
    today = datetime.date.today()
    since = today - datetime.timedelta(days=days)
    date_range = f"{since}..{today}"

    if source == "github":
        return _fetch_github(date_range, top_n, sort_order, query_extra, lang)
    elif source == "gitee":
        return _fetch_gitee(top_n, since, today, lang)
    elif source == "gitlab":
        return _fetch_gitlab(top_n, since, today)
    else:
        return [], since, today

def _fetch_github(date_range, top_n, sort_order, query_extra, lang):
    today = datetime.date.today()
    since = today - datetime.timedelta(days=7)
    base_q = f"created:{date_range}"
    if query_extra:
        base_q = f"{query_extra}+{base_q}"
    if lang:
        base_q = f"language:{lang}+{base_q}"

    cache_key = f"gh:{base_q}:{sort_order}:{top_n}"
    cached = _cache_get(cache_key)
    if cached:
        return cached["items"], datetime.date.fromisoformat(cached["since"]), datetime.date.fromisoformat(cached["until"])

    url = (f"https://api.github.com/search/repositories"
           f"?q={base_q}&sort=stars&order={sort_order}&per_page={min(top_n, 100)}")
    req = urllib.request.Request(url, headers={
        "User-Agent": "GitHubTrendingSkill/2.0",
        "Accept": "application/vnd.github.v3+json",
    })
    try:
        data = json.loads(urllib.request.urlopen(req).read())
        items = data.get("items", [])
        _cache_set(cache_key, {"items": items, "since": str(since), "until": str(today)})
        return items, since, today
    except Exception as e:
        print(f"[ERROR] GitHub: {e}", file=sys.stderr)
        return [], since, today

def _fetch_gitee(top_n, since, today, lang=None):
    """Gitee trending via search API."""
    cache_key = f"gitee:{since}:{today}:{top_n}"
    cached = _cache_get(cache_key)
    if cached:
        return cached["items"], since, today
    try:
        url = f"https://gitee.com/api/v5/search/repositories?q=created_at:>={since}&sort=stars&order=desc&per_page={min(top_n,20)}"
        if lang:
            url += f"&language={lang}"
        req = urllib.request.Request(url, headers={"User-Agent": "TrendingSkill/2.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=10).read())
        items = []
        for r in data if isinstance(data, list) else data.get("items", data.get("content", [])):
            items.append({
                "full_name": r.get("full_name", r.get("path_with_namespace","")),
                "stargazers_count": r.get("stargazers_count", r.get("stars_count",0)),
                "description": r.get("description",""),
                "language": r.get("language",""),
                "html_url": r.get("html_url", r.get("url","")),
                "forks_count": r.get("forks_count",0),
                "created_at": r.get("created_at",""),
            })
        _cache_set(cache_key, {"items": items, "since": str(since), "until": str(today)})
        return items, since, today
    except Exception as e:
        print(f"[WARN] Gitee: {e}", file=sys.stderr)
        return [], since, today

def _fetch_gitlab(top_n, since, today):
    """GitLab trending via public API."""
    cache_key = f"gitlab:{since}:{today}:{top_n}"
    cached = _cache_get(cache_key)
    if cached:
        return cached["items"], since, today
    try:
        url = f"https://gitlab.com/api/v4/projects?order_by=stars&sort=desc&per_page={min(top_n,20)}&created_after={since}"
        req = urllib.request.Request(url, headers={"User-Agent": "TrendingSkill/2.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=10).read())
        items = []
        for r in data:
            items.append({
                "full_name": r.get("path_with_namespace",""),
                "stargazers_count": r.get("star_count",0),
                "description": r.get("description",""),
                "language": "N/A",
                "html_url": r.get("web_url",""),
                "forks_count": r.get("forks_count",0),
                "created_at": r.get("created_at",""),
            })
        _cache_set(cache_key, {"items": items, "since": str(since), "until": str(today)})
        return items, since, today
    except Exception as e:
        print(f"[WARN] GitLab: {e}", file=sys.stderr)
        return [], since, today

# ═══════════════════════ Filters ═══════════════════════

def ai_score(repo):
    name = (repo.get("full_name", "") + " " + (repo.get("description") or "")).lower()
    score = 0
    for kw in AI_KEYWORDS:
        if kw in name:
            score += 1
    for magic in ["skill", "agent", "mcp", "codex"]:
        if magic in repo.get("full_name", "").lower():
            score += 2
    return min(score, 10)

def reorder_ai_first(items, boost=5):
    scored = [(ai_score(r), i, r) for i, r in enumerate(items)]
    scored.sort(key=lambda x: (-x[0] * boost - (1.0 / (x[1] + 1)), x[1]))
    return [r for _, _, r in scored]

def filter_by_keyword(items, keyword):
    kw = keyword.lower()
    matched = [r for r in items if kw in (r.get("full_name", "") + " " + (r.get("description") or "")).lower()]
    matched.sort(key=lambda r: r.get("stargazers_count", 0), reverse=True)
    return matched

def auto_recommend(items):
    tags = []
    for r in items:
        reasons = []
        name = r.get("full_name", "")
        desc = (r.get("description") or "")
        stars = r.get("stargazers_count", 0)
        if stars > 5000: reasons.append("爆款")
        elif stars > 1000: reasons.append("热门")
        if ai_score(r) >= 4: reasons.append("AI")
        if any(kw in name.lower() for kw in ["skill", "plugin"]): reasons.append("可扩展")
        if "tutorial" in desc.lower() or "教程" in desc: reasons.append("学习资源")
        if "rust" in (name+desc).lower(): reasons.append("Rust")
        if "python" in (name+desc).lower(): reasons.append("Python")
        if not reasons: reasons.append("新秀")
        tags.append(" · ".join(reasons))
    return tags

def search_hot_topic(topic):
    TOPIC_MAP = {"deepseek":"deepseek","ai":"ai+agent+llm","web3":"web3+blockchain","rust":"rust+language","安全":"security","前端":"frontend+ui","游戏":"game+engine","视频":"video","量化":"quant"}
    for k, v in TOPIC_MAP.items():
        if k in topic.lower(): return v
    return topic.replace(" ", "+")

# ═══════════════════════ Clustering ═══════════════════════

def cluster_topics(items):
    """Group repos into topic clusters."""
    clusters = {k: [] for k in TOPIC_CLUSTERS}
    unclustered = []
    for r in items:
        name = (r.get("full_name","") + " " + (r.get("description") or "")).lower()
        placed = False
        for cluster_name, keywords in TOPIC_CLUSTERS.items():
            if any(kw in name for kw in keywords):
                clusters[cluster_name].append(r)
                placed = True
                break
        if not placed:
            unclustered.append(r)
    if unclustered:
        clusters["📦 其他"] = unclustered
    return {k: v for k, v in clusters.items() if v}

# ═══════════════════════ Growth ═══════════════════════

def estimate_star_growth(repo, days=7):
    stars = repo.get("stargazers_count", 0)
    created = repo.get("created_at", "")
    if created:
        try:
            created_date = datetime.datetime.strptime(created[:10], "%Y-%m-%d").date()
            age_days = max((datetime.date.today() - created_date).days, 1)
        except:
            age_days = 30
    else:
        age_days = 30
    return int(min((stars / max(age_days, 1)) * 7, stars))

def enrich_with_growth(items):
    for r in items:
        r["_growth_estimate"] = estimate_star_growth(r)
    return items

# ═══════════════════════ History ═══════════════════════

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_history(items, week_label=None):
    today = datetime.date.today()
    label = week_label or f"{today - datetime.timedelta(days=7)}~{today}"
    prev = load_history()
    prev[label] = [{"name":r.get("full_name"),"stars":r.get("stargazers_count"),"desc":(r.get("description")or"")[:80]} for r in items[:30]]
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(prev, f, ensure_ascii=False, indent=2)

def compare_with_history(items):
    hist = load_history()
    if not hist: return items, {}
    labels = sorted(hist.keys())
    if not labels: return items, {}
    last_week = hist.get(labels[-1], [])
    last_names = {r["name"]: r["stars"] for r in last_week}
    changes = {}
    for r in items:
        name = r.get("full_name")
        if name in last_names:
            delta = r.get("stargazers_count",0) - last_names[name]
            changes[name] = f"📈+{delta}" if delta > 0 else (f"📉{delta}" if delta < 0 else "➡️")
        else:
            changes[name] = "🆕"
    return items, changes

# ═══════════════════════ Since Last Check ═══════════════════════

def get_last_check():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return datetime.datetime.fromisoformat(json.load(f).get("last_check", "2000-01-01T00:00:00"))
    return datetime.datetime(2000, 1, 1)

def update_last_check():
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump({"last_check": datetime.datetime.now().isoformat()}, f)

def filter_since_last_check(items):
    """Return only repos created since last check."""
    last = get_last_check()
    filtered = []
    for r in items:
        created = r.get("created_at", "")
        if created:
            try:
                cd = datetime.datetime.strptime(created[:19], "%Y-%m-%dT%H:%M:%S")
                if cd > last:
                    filtered.append(r)
            except:
                filtered.append(r)
        else:
            filtered.append(r)
    return filtered

# ═══════════════════════ Render ═══════════════════════

def render(items, template="compact", persona="default", top_n=10, sort_order="desc",
           since=None, today=None, extra_tags=None, changes=None, clustered=False):
    if clustered:
        return _render_clustered(items, template, persona, top_n, sort_order, since, today, extra_tags, changes)

    p = PERSONAS.get(persona, PERSONAS["default"])
    tmpl = DISPLAY_TEMPLATES.get(template, DISPLAY_TEMPLATES["compact"])
    compact = p.get("compact", False)

    lines = []
    if not compact and p["prefix"]:
        lines.append(p["prefix"])
    if not compact and since and today:
        lines.append(f"📅 {since} ~ {today}  |  Top {top_n}  |  {sort_order.upper()}")
        lines.append("")

    use_items = items[:top_n]
    tags = extra_tags or auto_recommend(use_items)

    for i, r in enumerate(use_items):
        name = r.get("full_name", "?")
        stars = r.get("stargazers_count", 0)
        lang = r.get("language") or "?"
        desc = (r.get("description") or "N/A")
        url = r.get("html_url", "")
        growth = r.get("_growth_estimate")
        desc = desc[:60] + ("…" if len(desc) > 60 else "") if compact else desc[:120]
        sep = "─" * (40 - len(f"#{i+1}"))
        line = tmpl.format(i=i+1, name=name, stars=stars, lang=lang, desc=desc, url=url, sep=sep)

        if not compact:
            extras = []
            t = tags[i] if i < len(tags) else ""
            if t and template in ("card","bullet"): extras.append(f"🏷 {t}")
            if growth: extras.append(f"📊~{growth}/周")
            if changes and name in changes: extras.append(changes[name])
            if extras: line = line.rstrip() + "  " + " | ".join(extras)

        lines.append(line)
        if not compact: lines.append("")

    if not compact and p["suffix"]:
        lines.append(p["suffix"])
    return "\n".join(lines)


def _render_clustered(clusters, template, persona, top_n, sort_order, since, today, extra_tags, changes):
    p = PERSONAS.get(persona, PERSONAS["default"])
    lines = []
    if not p.get("compact") and p["prefix"]:
        lines.append(p["prefix"])
    lines.append(f"📅 {since} ~ {today}  |  Top {top_n}  |  按主题聚类")
    lines.append("")

    count = 0
    for cluster_name, repos in clusters.items():
        if count >= top_n: break
        lines.append(f"\n## {cluster_name} ({len(repos)} 个项目)")
        lines.append("")
        for r in repos:
            if count >= top_n: break
            name = r.get("full_name", "?")
            stars = r.get("stargazers_count", 0)
            desc = ((r.get("description") or "N/A")[:100])
            lines.append(f"  {count+1}. {name}  STAR:{stars}  |  {desc}")
            count += 1
    return "\n".join(lines)


def save_output(text, path=None):
    if path is None:
        path = os.path.join(SCRIPT_DIR, "..", "trending_output.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path

# ═══════════════════════ CLI ═══════════════════════

def main():
    parser = argparse.ArgumentParser(description="GitHub Trending CLI v2")
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument("--sort", choices=["desc","asc"], default="desc")
    parser.add_argument("--keyword", type=str)
    parser.add_argument("--lang", type=str)
    parser.add_argument("--source", choices=["github","gitee","gitlab"], default="github")
    parser.add_argument("--persona", type=str, default="default", choices=list(PERSONAS.keys()))
    parser.add_argument("--template", type=str, default="compact", choices=list(DISPLAY_TEMPLATES.keys()))
    parser.add_argument("--ai-first", action="store_true")
    parser.add_argument("--recommend", action="store_true")
    parser.add_argument("--topic", type=str)
    parser.add_argument("--query", type=str)
    parser.add_argument("--save", type=str)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--history", action="store_true")
    parser.add_argument("--growth", action="store_true")
    parser.add_argument("--cluster", action="store_true", help="Group by topic clusters")
    parser.add_argument("--since-last", action="store_true", help="Only show repos since last check")
    parser.add_argument("--no-cache", action="store_true", help="Bypass cache")
    args = parser.parse_args()

    if args.no_cache and os.path.exists(CACHE_DIR):
        import shutil; shutil.rmtree(CACHE_DIR)

    extra_parts = []
    if args.topic: extra_parts.append(search_hot_topic(args.topic))
    if args.query: extra_parts.append(args.query)
    extra_q = "+".join(extra_parts) if extra_parts else ""

    items, since, today = fetch_trending(
        days=args.days, top_n=max(args.top, 30), sort_order=args.sort,
        query_extra=extra_q, lang=args.lang, source=args.source
    )

    if not items:
        print("No results found.")
        sys.exit(1)

    if args.keyword: items = filter_by_keyword(items, args.keyword)
    if args.ai_first: items = reorder_ai_first(items)
    if args.growth: items = enrich_with_growth(items)
    if args.since_last:
        items = filter_since_last_check(items)
        update_last_check()
    if args.sort == "asc": items = list(reversed(items))

    changes = None
    if args.history:
        items, changes = compare_with_history(items)
        save_history(items)

    tags = auto_recommend(items) if args.recommend else None

    if args.cluster:
        clusters = cluster_topics(items)
        output = render(clusters, template=args.template, persona=args.persona,
                        top_n=args.top, sort_order=args.sort, since=since, today=today,
                        extra_tags=tags, changes=changes, clustered=True)
    else:
        output = render(items, template=args.template, persona=args.persona,
                        top_n=args.top, sort_order=args.sort, since=since, today=today,
                        extra_tags=tags, changes=changes)

    print(output)

    if args.save: save_output(output, args.save)
    if args.json:
        jp = args.save or os.path.join(SCRIPT_DIR, "..", "trending_raw.json")
        with open(jp, "w", encoding="utf-8") as f:
            json.dump(items[:args.top], f, ensure_ascii=False, indent=2, default=str)


if __name__ == "__main__":
    main()
