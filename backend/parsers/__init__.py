import importlib
import pkgutil
from pathlib import Path
from typing import Optional
from .base import BaseParser

_registry: dict = {}
_initialized = False


def _discover():
    global _initialized
    if _initialized:
        return
    _initialized = True
    import_path = Path(__file__).parent
    for _, module_name, _ in pkgutil.iter_modules([str(import_path)]):
        if module_name not in ("base", "__init__"):
            importlib.import_module(f".{module_name}", package=__package__)


def register_parser(cls):
    instance = cls()
    _registry[instance.platform_name] = instance
    return cls


def get_parser(platform: str) -> Optional[BaseParser]:
    _discover()
    return _registry.get(platform)


def detect_parser(file_path: str) -> Optional[BaseParser]:
    _discover()
    for parser in _registry.values():
        if parser.can_parse(file_path):
            return parser
    return None


def detect_parser_for_url(url: str) -> Optional[BaseParser]:
    _discover()
    for parser in _registry.values():
        if parser.can_parse_url(url):
            return parser
    return None


def list_platforms() -> list:
    _discover()
    return list(_registry.keys())
