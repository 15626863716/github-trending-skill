"""
Example plugins for GitHub Trending Skill.
Copy and customize — drop .py files in plugins/ directory.
"""
from github_trending.plugins import BasePlugin

class KeywordBoosterPlugin(BasePlugin):
    """Boost repos matching custom keywords."""
    name = "keyword-booster"
    version = "1.0"
    author = "you"
    description = "Boost repos with custom keywords to top"

    MY_KEYWORDS = ["starter", "template", "beginner-friendly"]

    def on_post_fetch(self, items):
        if not items: return items
        boosted, rest = [], []
        for r in items:
            name = (r.get("full_name","") + " " + (r.get("description") or "")).lower()
            (boosted if any(kw in name for kw in self.MY_KEYWORDS) else rest).append(r)
        return boosted + rest

class DescriptionTrimmerPlugin(BasePlugin):
    """Trim descriptions for token efficiency."""
    name = "desc-trimmer"
    version = "1.0"
    author = "you"
    description = "Trim long descriptions for token efficiency"

    MAX_LEN = 50

    def on_post_fetch(self, items):
        if not items: return items
        for r in items:
            d = r.get("description","")
            if d and len(d) > self.MAX_LEN:
                r["description"] = d[:self.MAX_LEN] + "..."
        return items
