#!/usr/bin/env python3
"""
Plugin System — users add custom features by dropping .py files in plugins/.
Each plugin file must define a `register(engine)` function.
"""

import importlib, sys, os, json, inspect
from pathlib import Path
from abc import ABC, abstractmethod

PLUGIN_DIR = Path(__file__).parent.parent / "plugins"

class BasePlugin(ABC):
    """Plugin base class. Override any of these hooks."""
    name = "unnamed"
    version = "1.0"
    author = "unknown"
    description = ""

    def on_pre_fetch(self, kwargs): return kwargs
    def on_post_fetch(self, items): return items
    def on_pre_render(self, items, kwargs): return items, kwargs
    def on_post_render(self, output): return output
    def on_cli_extend(self, parser): pass
    def on_export(self, items, fmt): return items

class PluginLoader:
    """Discovery + loading of user plugins from plugins/ dir."""
    def __init__(self, plugin_dir=None):
        self.dir = Path(plugin_dir or PLUGIN_DIR)
        self.plugins = []
    
    def discover(self):
        self.plugins = []
        if not self.dir.exists(): return self.plugins
        for f in sorted(self.dir.glob("*.py")):
            if f.name.startswith("_"): continue
            try:
                spec = importlib.util.spec_from_file_location(f.stem, f)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                if hasattr(mod, "register"):
                    reg_fn = mod.register
                    sig = inspect.signature(reg_fn)
                    if len(sig.parameters) >= 1:
                        reg_fn(self)  # call with plugin loader
                    else:
                        reg_fn()
                # Scan for BasePlugin subclasses
                for name, obj in inspect.getmembers(mod):
                    if inspect.isclass(obj) and issubclass(obj, BasePlugin) and obj is not BasePlugin:
                        self.plugins.append(obj())
            except Exception as e:
                print(f"[WARN] Plugin {f.name}: {e}", file=sys.stderr)
        return self.plugins
    
    def hook(self, method, *args, **kwargs):
        for p in self.plugins:
            if hasattr(p, method):
                try:
                    result = getattr(p, method)(*args, **kwargs)
                    if result is not None and method.startswith("on_"):
                        if method in ("on_pre_fetch",):
                            kwargs = result
                        elif method in ("on_post_fetch", "on_post_render", "on_export"):
                            args = (result,) + args[1:]
                        elif method in ("on_pre_render",):
                            args, kwargs = result
                except Exception as e:
                    print(f"[WARN] Plugin {p.name}.{method}: {e}", file=sys.stderr)
        if args and len(args) == 1:
            return args[0]
        return args[0] if args else kwargs
