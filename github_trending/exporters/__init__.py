"""Exporter base + registry."""
from abc import ABC, abstractmethod

class BaseExporter(ABC):
    name = "base"
    @abstractmethod
    def export(self, items, output_path, **kwargs): pass

_EXPORTERS = {}

def register_exporter(cls):
    _EXPORTERS[cls.name] = cls
    return cls

def get_exporter(name):
    return _EXPORTERS.get(name)

def exporter_names():
    return list(_EXPORTERS.keys())
