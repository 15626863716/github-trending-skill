#!/usr/bin/env python3
"""GitHub Trending - Core Engine (OOP)"""

import urllib.request, urllib.error, json, datetime, os, time, hashlib
from pathlib import Path

CACHE_DIR = Path(__file__).parent.parent / ".cache"
CACHE_TTL = 1800

class CacheManager:
    def __init__(self, cache_dir=None, ttl=CACHE_TTL):
        self.dir = Path(cache_dir or CACHE_DIR); self.ttl = ttl
        self.dir.mkdir(parents=True, exist_ok=True)
    def _kp(self, key): return self.dir / f"{hashlib.md5(key.encode()).hexdigest()}.json"
    def get(self, key):
        p = self._kp(key)
        if p.exists() and time.time() - p.stat().st_mtime < self.ttl:
            return json.loads(p.read_text(encoding="utf-8"))
        return None
    def set(self, key, data): self._kp(key).write_text(json.dumps(data), encoding="utf-8")
    def clear(self):
        if self.dir.exists(): import shutil; shutil.rmtree(self.dir)

class TrendingEngine:
    def __init__(self, cache=None): self.cache = cache or CacheManager()

    def fetch(self, source="github", days=7, top_n=10, sort_order="desc", extra_query="", lang=None):
        handler = getattr(self, f"_fetch_{source}", self._fetch_github)
        return handler(days, top_n, sort_order, extra_query, lang)

    def _fetch_github(self, days, top_n, sort_order, extra_query, lang):
        today = datetime.date.today(); since = today - datetime.timedelta(days=days)
        q = f"created:{since}..{today}"
        if extra_query: q = f"{extra_query}+{q}"
        if lang: q = f"language:{lang}+{q}"
        ck = f"gh:{q}:{sort_order}:{top_n}"
        cached = self.cache.get(ck)
        if cached: return cached["items"], since, today
        url = (f"https://api.github.com/search/repositories"
               f"?q={q}&sort=stars&order={sort_order}&per_page={min(top_n,100)}")
        req = urllib.request.Request(url, headers={"User-Agent":"GHTSkill/3.0","Accept":"application/vnd.github.v3+json"})
        try:
            items = json.loads(urllib.request.urlopen(req, timeout=15).read()).get("items",[])
            self.cache.set(ck, {"items":items})
            return items, since, today
        except Exception as e: return [], since, today

    def _fetch_gitee(self, days, top_n, sort_order, extra_query, lang):
        today = datetime.date.today(); since = today - datetime.timedelta(days=days)
        ck = f"ge:{since}:{top_n}"
        cached = self.cache.get(ck)
        if cached: return cached["items"], since, today
        try:
            url = f"https://gitee.com/api/v5/search/repositories?q=created_at:>={since}&sort=stars&order=desc&per_page={min(top_n,20)}"
            if lang: url += f"&language={lang}"
            req = urllib.request.Request(url, headers={"User-Agent":"GHTSkill/3.0"})
            raw = json.loads(urllib.request.urlopen(req, timeout=10).read())
            pool = raw if isinstance(raw,list) else raw.get("items",raw.get("content",[]))
            items = [{"full_name":r.get("full_name",r.get("path_with_namespace","")),
                      "stargazers_count":r.get("stargazers_count",r.get("stars_count",0)),
                      "description":r.get("description",""),"language":r.get("language",""),
                      "html_url":r.get("html_url",r.get("url","")),"forks_count":r.get("forks_count",0),
                      "created_at":r.get("created_at",""),"source":"gitee"} for r in pool]
            self.cache.set(ck, {"items":items})
            return items, since, today
        except: return [], since, today

    def _fetch_gitlab(self, days, top_n, sort_order, extra_query, lang):
        today = datetime.date.today(); since = today - datetime.timedelta(days=days)
        ck = f"gl:{since}:{top_n}"
        cached = self.cache.get(ck)
        if cached: return cached["items"], since, today
        try:
            url = f"https://gitlab.com/api/v4/projects?order_by=stars&sort=desc&per_page={min(top_n,20)}&created_after={since}"
            req = urllib.request.Request(url, headers={"User-Agent":"GHTSkill/3.0"})
            raw = json.loads(urllib.request.urlopen(req, timeout=10).read())
            items = [{"full_name":r.get("path_with_namespace",""),
                      "stargazers_count":r.get("star_count",0),
                      "description":r.get("description",""),"language":"N/A",
                      "html_url":r.get("web_url",""),"forks_count":r.get("forks_count",0),
                      "created_at":r.get("created_at",""),"source":"gitlab"} for r in raw]
            self.cache.set(ck, {"items":items})
            return items, since, today
        except: return [], since, today
