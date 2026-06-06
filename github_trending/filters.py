#!/usr/bin/env python3
"""Filter pipeline with OOP — plugin-friendly extension points."""

from abc import ABC, abstractmethod

class BaseFilter(ABC):
    @abstractmethod
    def apply(self, items, **kwargs): pass

class AIFilter(BaseFilter):
    AI_KW = ["ai","llm","gpt","agent","skill","codex","claude","chatgpt","openai",
             "langchain","rag","vector","embedding","transformer","diffusion",
             "stable-diffusion","midjourney","prompt","fine-tune","llama","mistral",
             "gemini","copilot","cursor","windsurf","mcp","tool","automation",
             "neural","deep-learning","machine-learning","nlp","cv",
             "token","context","inference","sft","rlhf","dpo"]
    MAGIC = ["skill","agent","mcp","codex"]
    
    @classmethod
    def score(cls, repo):
        name = (repo.get("full_name","") + " " + (repo.get("description") or "")).lower()
        s = sum(1 for kw in cls.AI_KW if kw in name)
        s += sum(2 for m in cls.MAGIC if m in repo.get("full_name","").lower())
        return min(s, 10)
    
    def apply(self, items, boost=5, **kwargs):
        scored = [(self.score(r), i, r) for i, r in enumerate(items)]
        scored.sort(key=lambda x: (-x[0] * boost - 1.0/(x[1]+1), x[1]))
        return [r for _,_,r in scored]

class KeywordFilter(BaseFilter):
    def apply(self, items, keyword="", **kwargs):
        if not keyword: return items
        kw = keyword.lower()
        matched = [r for r in items if kw in (r.get("full_name","")+" "+(r.get("description") or "")).lower()]
        matched.sort(key=lambda r: r.get("stargazers_count",0), reverse=True)
        return matched or items

class SortFilter(BaseFilter):
    def apply(self, items, order="desc", **kwargs):
        return sorted(items, key=lambda r: r.get("stargazers_count",0), reverse=(order=="desc"))

class SinceLastFilter(BaseFilter):
    def __init__(self, state_path=None):
        import json, datetime as dt
        from pathlib import Path
        self.state_path = Path(state_path or (Path(__file__).parent.parent / ".last_check.json"))
    
    def apply(self, items, **kwargs):
        import json, datetime as dt
        last = dt.datetime(2000,1,1)
        if self.state_path.exists():
            try:
                last = dt.datetime.fromisoformat(json.loads(self.state_path.read_text())["last_check"])
            except: pass
        filtered = []
        for r in items:
            try:
                cd = dt.datetime.strptime(r.get("created_at","")[:19],"%Y-%m-%dT%H:%M:%S")
                if cd > last: filtered.append(r)
            except: filtered.append(r)
        self.state_path.parent.mkdir(exist_ok=True)
        self.state_path.write_text(json.dumps({"last_check":dt.datetime.now().isoformat()}))
        return filtered

class FilterPipeline:
    def __init__(self): self.filters = []
    def add(self, f: BaseFilter): self.filters.append(f); return self
    def run(self, items, **kwargs):
        for f in self.filters:
            try:
                items = f.apply(items, **kwargs)
            except Exception as e:
                import sys; print(f"[WARN] Filter {type(f).__name__}: {e}", file=sys.stderr)
        return items
