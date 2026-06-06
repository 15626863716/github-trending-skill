"""
GitHub Trending Skill — OOP engine with plugin system.
Usage:
    from github_trending import TrendingEngine
    engine = TrendingEngine()
    items, since, today = engine.fetch()
"""

from .engine import TrendingEngine, CacheManager
from .filters import FilterPipeline, AIFilter, KeywordFilter, SortFilter, SinceLastFilter
from .renderer import get_renderer, RENDERER_MAP
from .components import PersonaManager, TopicClusterer, HistoryTracker
from .plugins import PluginLoader, BasePlugin
from .exporters import get_exporter, exporter_names
from .notifiers import get_notifier, notifier_names

__version__ = "3.0.0"
__all__ = [
    "TrendingEngine", "CacheManager",
    "FilterPipeline", "AIFilter", "KeywordFilter", "SortFilter", "SinceLastFilter",
    "get_renderer", "PersonaManager", "TopicClusterer", "HistoryTracker",
    "PluginLoader", "BasePlugin",
    "get_exporter", "exporter_names", "get_notifier", "notifier_names",
]
