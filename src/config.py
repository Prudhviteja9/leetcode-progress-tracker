# src/config.py
from __future__ import annotations
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class FeatureFlags:
    ENABLE_GRAPHQL: bool = True
    ENABLE_GOALS: bool = True
    ENABLE_SUGGESTIONS: bool = True

DEFAULT_USERNAME = os.getenv("DEFAULT_USERNAME", "").strip()
LEETCODE_COOKIE = os.getenv("LEETCODE_COOKIE", "").strip()

FLAGS = FeatureFlags()

APP_TITLE = "LeetCode Progress Tracker"
CACHE_DIR = ".cache"
USAGE_LOG = "logs/usage.csv"
