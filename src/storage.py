# src/storage.py
from __future__ import annotations
import os, json, hashlib
from typing import Any
from .config import CACHE_DIR

def _ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)

def _keyify(*parts: str) -> str:
    key = "::".join(parts)
    return hashlib.sha1(key.encode()).hexdigest()

def save_json(key_parts: list[str], data: Any) -> str:
    _ensure_dir(CACHE_DIR)
    fname = os.path.join(CACHE_DIR, _keyify(*key_parts) + ".json")
    with open(fname, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    return fname

def load_json(key_parts: list[str]) -> Any | None:
    fname = os.path.join(CACHE_DIR, _keyify(*key_parts) + ".json")
    if not os.path.exists(fname):
        return None
    with open(fname, "r", encoding="utf-8") as f:
        return json.load(f)
