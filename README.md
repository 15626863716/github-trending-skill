# 🔥 GitHub Trending Skill

[![Skill](https://img.shields.io/badge/Codex-Skill-0969da)](https://github.com)
[![MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Weekly Update](https://github.com/YOUR_USER/github-trending/actions/workflows/trending.yml/badge.svg)](https://github.com/YOUR_USER/github-trending/actions)

Codex Skill — 全功能 GitHub Trending 查询引擎，**30+ 特性**，支持多源查询、主题聚类、RSS 订阅、Notion/飞书导出、跨平台定时、通知推送。

## 安装

```bash
@skill-installer github-trending
```

## 功能矩阵

### 🔍 查询与筛选
`--top 20` · `--days 14` · `--keyword "agent"` · `--lang rust` · `--topic "deepseek"` · `--sort asc` · `--ai-first` · `--source gitee/gitlab` · `--since-last` 增量查询

### 🎨 展示风格
`--template card/bullet/table/markdown/compact` · `--persona 御姐/猫娘/中二/毒舌/活泼/极简/token_saver` · `--recommend` 自动标签 · `--growth` 增速估算 · `--history` 周环比 · `--cluster` 主题聚类

### 📤 输出与导出
| 脚本 | 功能 |
|------|------|
| `generate_webpage.py` | HTML 排名页（深色/浅色切换） |
| `rss_feed.py` | RSS/Atom 订阅源 |
| `export_notion.py` | 同步到 Notion 数据库 |
| `export_feishu.py` | 推送到飞书机器人 |
| `notify.py` | Email / 微信 / Telegram 通知 |
| `interactive.py` | 终端交互式浏览器 |

### ⚡ 自动化
| 能力 | 实现 |
|------|------|
| 跨平台定时 | `schedule.py` (Win/Mac/Linux) |
| Docker 部署 | `Dockerfile` |
| GitHub Actions | 每周自动运行，提交静态页面 |

## 快速开始

```bash
# 全功能：AI优先 + 卡片 + 推荐 + 增速 + 历史
python scripts/trending.py --ai-first --template card --recommend --growth --history

# Gitee 趋势
python scripts/trending.py --source gitee --top 15

# 主题聚类
python scripts/trending.py --cluster --template card

# 完整流水线
python scripts/trending.py --json --save data.json
python scripts/generate_webpage.py --input data.json -o trending.html
python scripts/rss_feed.py --input data.json -o feed.xml
python scripts/notify.py --channel telegram --input output/trending.txt

# Docker
docker build -t github-trending . && docker run -v ./output:/app/output github-trending
```

## 项目结构

```
github-trending/
├── SKILL.md                   # Skill 入口
├── README.md
├── Dockerfile                 # 容器化部署
├── .github/workflows/         # GitHub Actions
├── agents/openai.yaml
├── references/personas.md
└── scripts/
    ├── trending.py            # 核心引擎 (30+ 特性)
    ├── render.py              # 多风格渲染
    ├── generate_webpage.py    # HTML 排名页
    ├── rss_feed.py            # RSS 生成
    ├── interactive.py         # 交互式 CLI
    ├── notify.py              # 通知推送
    ├── schedule.py            # 跨平台定时
    ├── export_notion.py       # Notion 导出
    └── export_feishu.py       # 飞书导出
```

## License

MIT
