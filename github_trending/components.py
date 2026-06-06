#!/usr/bin/env python3
"""Persona manager + clustering + history — OOP."""

import datetime, json, os, hashlib
from pathlib import Path

# ── Personas ──
class Persona:
    def __init__(self, prefix="", suffix="", tone="neutral", compact=False):
        self.prefix, self.suffix, self.tone, self.compact = prefix, suffix, tone, compact
    
    def wrap(self, content, since=None, until=None, top_n=10, sort_order="desc"):
        if self.compact: return content
        parts = []
        if self.prefix: parts.append(self.prefix)
        parts.append(content)
        if self.suffix: parts.append(self.suffix)
        return "\n\n".join(parts)

class PersonaManager:
    PRESETS = {
        "default":  Persona("", "", "neutral"),
        "活泼":      Persona("🎉 嘿！来看看这周GitHub上大家疯狂打星的宝藏项目吧～", "💫 是不是超棒的！快去fork一个玩起来吧～", "lively"),
        "御姐":      Persona("嗯哼～本周GitHub上值得关注的项目，我已为你整理好了。", "好好看看，别浪费我一番心意。", "mature"),
        "青年":      Persona("老铁，这周GitHub上最火的项目来了，速看！", "冲就完了，别磨叽！", "youth"),
        "中二":      Persona("⚡吾之眷属啊，这周的GitHub圣域又涌现了一批值得膜拜的代码神器...", "——以上，便是本周被星光选中的代码之书。", "chuunibyou"),
        "猫娘":      Persona("喵～主人主人！这周的GitHub热点小喵帮你整理好啦 nya～", "喵～主人满意的话要给小喵一个star哦 nya～", "nekogirl"),
        "毒舌":      Persona("啧，这周的GitHub也就这点能看了，勉强给你列一下吧。", "就这？你确定要全看完？时间多的话当我没说。", "sarcastic"),
        "极简":      Persona("", "", "minimal"),
        "token_saver": Persona("", "", "minimal", compact=True),
    }
    
    @classmethod
    def get(cls, name="default"):
        return cls.PRESETS.get(name, cls.PRESETS["default"])
    
    @classmethod
    def add(cls, name, persona):
        cls.PRESETS[name] = persona
    
    @classmethod
    def names(cls):
        return list(cls.PRESETS.keys())

# ── Clustering ──
TOPIC_CLUSTERS = {
    "AI/LLM":         ["ai","llm","gpt","agent","langchain","rag","transformer","diffusion","llama","mistral","gemini","openai","claude","copilot"],
    "DevTools":       ["cli","tool","sdk","api","framework","library","plugin","extension","vscode","ide","debug"],
    "Frontend/UI":    ["frontend","ui","react","vue","angular","svelte","css","tailwind","component","design","animation"],
    "Backend/Infra":  ["server","api","database","cache","queue","proxy","gateway","kubernetes","docker","terraform","devops"],
    "Security":       ["security","vulnerability","exploit","crypto","auth","oauth","jwt","ssl","firewall","pentest"],
    "Data/Analytics": ["data","analytics","sql","etl","pipeline","visualization","dashboard","metrics","monitoring"],
    "Game/Graphics":  ["game","engine","graphics","opengl","vulkan","webgl","three","unity","unreal","shader"],
    "Learn/Tutorial": ["tutorial","learn","course","book","awesome","guide","cheatsheet","example"],
    "Rust":           ["rust","cargo","wasm","tokio","actix","bevy"],
    "Python":         ["python","pypi","django","flask","fastapi","pytorch","tensorflow","jupyter","pandas","numpy"],
}

class TopicClusterer:
    def __init__(self, clusters=None):
        self.clusters = clusters or TOPIC_CLUSTERS
    
    def cluster(self, items):
        result = {k: [] for k in self.clusters}
        unclustered = []
        for r in items:
            name = (r.get("full_name","") + " " + (r.get("description") or "")).lower()
            placed = False
            for cname, kws in self.clusters.items():
                if any(kw in name for kw in kws):
                    result[cname].append(r); placed = True; break
            if not placed: unclustered.append(r)
        if unclustered: result["Other"] = unclustered
        return {k: v for k, v in result.items() if v}
    
    def render(self, clusters, top_n=10):
        lines = [f"📊 Trending by Topic (Top {top_n})", ""]
        count = 0
        for cname, repos in clusters.items():
            if count >= top_n: break
            lines.append(f"\n## {cname} ({len(repos)})")
            for r in repos:
                if count >= top_n: break
                name = r.get("full_name","?"); stars = r.get("stargazers_count",0)
                desc = ((r.get("description") or "N/A")[:100])
                lines.append(f"  {count+1}. {name}  STAR:{stars}  |  {desc}")
                count += 1
        return "\n".join(lines)

# ── History ──
class HistoryTracker:
    def __init__(self, path=None):
        self.path = Path(path or (Path(__file__).parent.parent / "trending_history.json"))
    
    def save(self, items):
        today = datetime.date.today()
        label = f"{today - datetime.timedelta(days=7)}~{today}"
        prev = self.load_all()
        prev[label] = [{"name":r.get("full_name"),"stars":r.get("stargazers_count"),"desc":(r.get("description")or"")[:80]} for r in items[:30]]
        self.path.parent.mkdir(exist_ok=True)
        self.path.write_text(json.dumps(prev, ensure_ascii=False, indent=2), encoding="utf-8")
    
    def load_all(self):
        if self.path.exists():
            return json.loads(self.path.read_text(encoding="utf-8"))
        return {}
    
    def compare(self, items):
        hist = self.load_all()
        if not hist: return items, {}
        labels = sorted(hist.keys())
        last_week = hist.get(labels[-1], [])
        last_map = {r["name"]: r["stars"] for r in last_week}
        changes = {}
        for r in items:
            n = r.get("full_name")
            if n in last_map:
                d = r.get("stargazers_count",0) - last_map[n]
                changes[n] = f"+{d}" if d>0 else (f"{d}" if d<0 else "=")
            else:
                changes[n] = "NEW"
        return items, changes
    
    @staticmethod
    def fmt_change(c):
        if not c: return ""
        if c == "NEW": return "[NEW]"
        if c.startswith("+"): return f"[UP {c}]"
        if c.startswith("-"): return f"[DOWN {c}]"
        return "[~]"
