---
name: github-trending
description: |
  OOP GitHub trending query engine with 30+ features, plugin system, multi-source support.
  Use when user asks: GitHub trending, star飙升, 热门项目, 开源推荐, weekly trending,
  生成排名页, 定时推送, RSS, Notion export, 多源趋势 (Gitee/GitLab).
---
# GitHub Trending Skill v3

Object-oriented GitHub trending engine with plugin extensibility.

## Quick Start

```bash
github-trending --ai-first --template card --growth --history
github-trending --source gitee --top 10
github-trending --cluster --template card
github-trending --export html --export-output trending.html
```

## Architecture

```
TrendingEngine ─→ FilterPipeline ─→ Renderer ─→ PersonaManager ─→ Output
    │                  │                                    │
    ├─ CacheManager    ├─ AIFilter        ┌─ HTMLExporter   ├─ Notifiers
    ├─ GitHub API      ├─ KeywordFilter   ├─ RSSExporter    ├─ Exporters
    ├─ Gitee API       ├─ SortFilter      ├─ NotionExporter └─ PluginLoader
    └─ GitLab API      └─ SinceLastFilter └─ FeishuExporter
```

## Key Features

- **--source** github/gitee/gitlab
- **--lang** filter · **--keyword** search · **--topic** hot-topic
- **--template** compact/card/bullet/table/markdown
- **--persona** 活泼/御姐/猫娘/中二/毒舌/极简/token_saver
- **--growth** · **--history** · **--cluster** · **--since-last**
- **--export** html/rss/notion/feishu
- **--notify** email/wechat/telegram
- **plugins/** drop-in extension system
- **--list-plugins** · **--interactive**

## Extensibility

Custom renderers: subclass `BaseRenderer` in `github_trending/renderer.py`.
Custom filters: subclass `BaseFilter` in `github_trending/filters.py`.
Custom plugins: drop `.py` files extending `BasePlugin` in `plugins/`.
