#!/usr/bin/env python3
"""Renderer — OOP, strategy pattern. Users add custom renderers via plugins."""

from abc import ABC, abstractmethod
import datetime

class BaseRenderer(ABC):
    @abstractmethod
    def render(self, items, top_n=10, **kwargs):
        pass

class CompactRenderer(BaseRenderer):
    def render(self, items, top_n=10, **kwargs):
        lines = []
        for i, r in enumerate(items[:top_n]):
            desc = ((r.get("description") or "N/A")[:60])
            if len(r.get("description") or "") > 60: desc += "..."
            lines.append(f"{i+1}. {r['full_name']} STAR:{r.get('stargazers_count',0)} | {desc}")
        return "\n".join(lines)

class CardRenderer(BaseRenderer):
    def render(self, items, top_n=10, **kwargs):
        lines = []
        for i, r in enumerate(items[:top_n]):
            sep = "─"*(40-len(f"#{i+1}"))
            lang = r.get("language") or "?"
            desc = ((r.get("description") or "N/A")[:120])
            url = r.get("html_url","")
            lines.append(f"┌─ #{i+1} {sep}\n│ {r['full_name']}\n│ STAR:{r.get('stargazers_count',0)} | {lang}\n│ {desc}\n│ {url}\n└{sep}")
        return "\n".join(lines)

class BulletRenderer(BaseRenderer):
    def render(self, items, top_n=10, **kwargs):
        lines = []
        for i, r in enumerate(items[:top_n]):
            desc = ((r.get("description") or "N/A")[:120])
            lines.append(f"- **{r['full_name']}** STAR:{r.get('stargazers_count',0)}\n  {desc}\n  {r.get('html_url','')}\n")
        return "\n".join(lines)

class TableRenderer(BaseRenderer):
    def render(self, items, top_n=10, **kwargs):
        lines = ["| # | Repo | Stars | Lang | Description |", "|---|------|-------|------|-------------|"]
        for i, r in enumerate(items[:top_n]):
            desc = ((r.get("description") or "N/A")[:80])
            lines.append(f"| {i+1} | {r['full_name']} | {r.get('stargazers_count',0)} | {r.get('language','?')} | {desc} |")
        return "\n".join(lines)

class MarkdownRenderer(BaseRenderer):
    def render(self, items, top_n=10, **kwargs):
        lines = ["| # | Repo | Stars | Lang | Description |", "|---|------|-------|------|-------------|"]
        for i, r in enumerate(items[:top_n]):
            desc = ((r.get("description") or "N/A")[:80])
            lines.append(f"| {i+1} | [{r['full_name']}]({r.get('html_url','')}) | STAR:{r.get('stargazers_count',0)} | {r.get('language','?')} | {desc} |")
        return "\n".join(lines)

RENDERER_MAP = {
    "compact": CompactRenderer, "card": CardRenderer,
    "bullet": BulletRenderer, "table": TableRenderer, "markdown": MarkdownRenderer,
}

def get_renderer(name="compact"):
    return RENDERER_MAP.get(name, CompactRenderer)()
