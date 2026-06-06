---
name: github-trending
description: |
  Full-featured GitHub trending query engine with 30+ capabilities.
  Use when user asks about: GitHub trending, star飙升, 本周热门项目, GitHub排行榜,
  trending repos, 开源项目推荐, 每周GitHub趋势, 定时推送, 生成排名网页,
  multi-source trending (Gitee/GitLab), RSS feed, Notion/Feishu export.
  Also use for: 推送通知, 跨平台定时, 主题聚类, 增量查询, 交互式浏览.
---
# GitHub Trending Skill

Full-featured GitHub trending query engine with multi-source support, topic clustering, RSS feeds, Notion/Feishu export, and more.

## Quick Start

```bash
# Basic with all bells
python scripts/trending.py --ai-first --template card --recommend --growth --history

# Gitee trending
python scripts/trending.py --source gitee --top 15

# Clustered by topic
python scripts/trending.py --cluster --template card

# Only repos since last check (incremental)
python scripts/trending.py --since-last --ai-first

# Interactive browser
python scripts/interactive.py

# Full pipeline: fetch -> webpage -> RSS -> notify
python scripts/trending.py --json --save data.json
python scripts/generate_webpage.py --input data.json --output trending.html
python scripts/rss_feed.py --input data.json --output feed.xml
python scripts/notify.py --channel telegram --input output/trending.txt
```

## Feature Map (30+)

### Query & Filter
`--top N`, `--days N`, `--keyword X`, `--lang X`, `--topic X`, `--sort asc/desc`, `--ai-first`, `--source github/gitee/gitlab`, `--query X`, `--since-last`, `--no-cache`

### Display & Style
`--template compact/card/bullet/table/markdown`, `--persona 活泼/御姐/青年/中二/猫娘/毒舌/极简/token_saver`, `--recommend`, `--growth`, `--history`, `--cluster`

### Output & Export
| Script | Purpose |
|--------|---------|
| `render.py` | Standalone style renderer |
| `generate_webpage.py` | HTML page (dark/light mode) |
| `rss_feed.py` | RSS/Atom XML feed |
| `export_notion.py` | Push to Notion database |
| `export_feishu.py` | Push to Feishu bot |
| `notify.py` | Email / WeChat / Telegram |
| `interactive.py` | Terminal browser |

### Automation
| Tool | Description |
|------|-------------|
| `schedule.py` | Cross-platform scheduler (Win/Mac/Linux) |
| `Dockerfile` | Containerized deployment |
| `.github/workflows/trending.yml` | Auto-run weekly, commit static page |

### Extensibility
Edit dicts in `scripts/trending.py`: `PERSONAS`, `DISPLAY_TEMPLATES`, `AI_KEYWORDS`, `TOPIC_CLUSTERS`.
