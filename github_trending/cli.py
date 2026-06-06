#!/usr/bin/env python3
"""Unified CLI entry point for GitHub Trending Skill."""
import sys, json, argparse, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from github_trending import (
    TrendingEngine, FilterPipeline,
    AIFilter, KeywordFilter, SortFilter, SinceLastFilter,
    get_renderer, PersonaManager, TopicClusterer, HistoryTracker,
    PluginLoader, get_exporter, exporter_names, get_notifier, notifier_names
)

def build_args():
    p = argparse.ArgumentParser(prog="github-trending", description="GitHub Trending CLI v3")
    p.add_argument("--top", type=int, default=10); p.add_argument("--days", type=int, default=7)
    p.add_argument("--sort", choices=["desc","asc"], default="desc")
    p.add_argument("--keyword", type=str); p.add_argument("--lang", type=str)
    p.add_argument("--source", choices=["github","gitee","gitlab"], default="github")
    p.add_argument("--persona", type=str, default="default")
    p.add_argument("--template", type=str, default="compact", choices=["compact","card","bullet","table","markdown"])
    p.add_argument("--ai-first", action="store_true"); p.add_argument("--topic", type=str)
    p.add_argument("--query", type=str); p.add_argument("--growth", action="store_true")
    p.add_argument("--history", action="store_true"); p.add_argument("--cluster", action="store_true")
    p.add_argument("--since-last", action="store_true"); p.add_argument("--no-cache", action="store_true")
    p.add_argument("--save", type=str); p.add_argument("--json", action="store_true")
    p.add_argument("--export", type=str, help=f"Export format: {', '.join(exporter_names())}")
    p.add_argument("--export-output", type=str, help="Export output path")
    p.add_argument("--notify", type=str, help=f"Notify via: {', '.join(notifier_names())}")
    p.add_argument("--list-plugins", action="store_true", help="List loaded plugins")
    p.add_argument("--interactive", action="store_true", help="Start interactive browser")
    p.add_argument("--export-key", type=str, help="API key for export"); p.add_argument("--export-id", type=str)
    return p

def topic_map(t):
    m = {"deepseek":"deepseek","ai":"ai+agent+llm","web3":"web3","安全":"security","前端":"frontend","游戏":"game"}
    return m.get(t.lower(), t.replace(" ","+"))

def main():
    args = build_args().parse_args()

    # Plugins
    loader = PluginLoader()
    loader.discover()
    if args.list_plugins:
        for p in loader.plugins:
            print(f"  {p.name} v{p.version} — {p.description}")
        return

    # Engine
    engine = TrendingEngine()
    if args.no_cache: engine.cache.clear()

    extra = "+".join([topic_map(args.topic)] if args.topic else []) + ("+"+args.query if args.query else "")
    items, since, today = engine.fetch(source=args.source, days=args.days, top_n=max(args.top,30),
                                        sort_order=args.sort, extra_query=extra, lang=args.lang)
    items = loader.hook("on_post_fetch", items)

    if not items:
        print("No results."); return

    # Filter pipeline
    pipeline = FilterPipeline()
    if args.ai_first: pipeline.add(AIFilter())
    if args.keyword: pipeline.add(KeywordFilter())
    if args.since_last: pipeline.add(SinceLastFilter())
    pipeline.add(SortFilter())
    items = pipeline.run(items, keyword=args.keyword or "", order=args.sort)

    # History
    changes = {}
    if args.history:
        ht = HistoryTracker()
        items, changes = ht.compare(items); ht.save(items)

    # Render
    renderer = get_renderer(args.template)
    output = renderer.render(items, top_n=args.top)

    # Persona wrap
    persona = PersonaManager.get(args.persona)
    output = persona.wrap(output, since, today, args.top, args.sort)
    output = loader.hook("on_post_render", output)
    print(output)

    # Save
    sp = args.save or None
    if sp or args.json:
        jp = sp or "trending_raw.json"
        with open(jp, "w", encoding="utf-8") as f:
            json.dump(items[:args.top], f, ensure_ascii=False, indent=2, default=str)

    # Cluster
    if args.cluster:
        tc = TopicClusterer()
        clusters = tc.cluster(items)
        print("\n" + tc.render(clusters, args.top))

    # Export
    if args.export:
        exp = get_exporter(args.export)
        if exp:
            kw = {"webhook_url": args.export_key} if args.export == "feishu" else \
                 {"api_key": args.export_key, "database_id": args.export_id} if args.export == "notion" else {}
            result = exp.export(items, args.export_output or f"trending.{args.export.replace('html','html')}", top_n=args.top, **kw)
            print(f"[EXPORT] {result}")

    # Notify
    if args.notify:
        notifier = get_notifier(args.notify)
        if notifier:
            notifier.send(output)

    # Interactive
    if args.interactive:
        from pathlib import Path
        jp = sp or "trending_raw.json"
        if Path(jp).exists():
            import subprocess, os
            subprocess.run([sys.executable, str(Path(__file__).parent.parent/"scripts"/"interactive.py"), "--input", jp])

if __name__ == "__main__":
    main()
