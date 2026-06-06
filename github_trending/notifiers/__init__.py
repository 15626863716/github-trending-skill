"""Notifier base + registry."""
from abc import ABC, abstractmethod

class BaseNotifier(ABC):
    name = "base"
    @abstractmethod
    def send(self, content, **kwargs): pass

_NOTIFIERS = {}
def register_notifier(cls):
    _NOTIFIERS[cls.name] = cls; return cls
def get_notifier(name):
    return _NOTIFIERS.get(name)
def notifier_names():
    return list(_NOTIFIERS.keys())
