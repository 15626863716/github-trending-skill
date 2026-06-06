# 🔥 GitHub Trending Skill v3

[![PyPI](https://img.shields.io/badge/pip-install-blue)](https://pypi.org)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**OOP architecture · Plugin system · 30+ features · Cross-platform**

```bash
pip install github-trending-skill
github-trending --ai-first --template card --cluster
```

## Quickstart

```bash
# Basic: AI-first top 10
github-trending --ai-first --template card

# With growth estimate, history, and clustering
github-trending --ai-first --growth --history --cluster

# Rust projects this week
github-trending --lang rust --top 15

# Gitee trending
github-trending --source gitee --top 10

# Generate HTML ranking page
github-trending --export html --export-output trending.html

# Your favorite persona
github-trending --persona 猫娘 --template card
```

## Features

| Category | Capabilities |
|----------|-------------|
| **Query** | `--source github/gitee/gitlab` · `--lang` · `--keyword` · `--topic` · `--days` · `--sort asc/desc` · `--ai-first` · `--since-last` · `--no-cache` |
| **Display** | `--template compact/card/bullet/table/markdown` · `--persona 活泼/御姐/猫娘/中二/毒舌/极简/token_saver` · `--growth` · `--history` · `--cluster` |
| **Export** | `--export html/rss/notion/feishu` · dark/light HTML theme |
| **Notify** | `--notify email/wechat/telegram` |
| **Plugins** | Drop `.py` files in `plugins/` — auto-discovered |
| **CLI** | `github-trending --interactive` — terminal browser |

## Architecture (OOP)

```
github_trending/
├── engine.py       TrendingEngine  — multi-source query + cache
├── filters.py      FilterPipeline  — AIFilter, KeywordFilter, SortFilter, SinceLastFilter
├── renderer.py     Renderer        — Compact/Card/Bullet/Table/Markdown (strategy pattern)
├── components.py   PersonaManager, TopicClusterer, HistoryTracker
├── plugins.py      PluginLoader    — auto-discovery, hooks
├── exporters/      HTMLExporter, RSSExporter, NotionExporter, FeishuExporter
├── notifiers/      EmailNotifier, WechatNotifier, TelegramNotifier
└── cli.py          Unified CLI
```

## Plugin System

Drop any `.py` file in `plugins/` directory. Implement `BasePlugin` hooks:

```python
from github_trending.plugins import BasePlugin

class MyPlugin(BasePlugin):
    name = "my-plugin"
    def on_post_fetch(self, items):
        # Boost repos with "rust" to top
        return sorted(items, key=lambda r: "rust" in r.get("full_name","").lower(), reverse=True)
```

Available hooks: `on_pre_fetch`, `on_post_fetch`, `on_pre_render`, `on_post_render`, `on_export`.

## Install from Source

```bash
git clone https://github.com/YOU/github-trending.git
cd github-trending
pip install -e .
github-trending --help
```

## License

MIT
