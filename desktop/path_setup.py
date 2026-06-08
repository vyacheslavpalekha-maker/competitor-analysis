"""Resolve project root and load .env before importing app services."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def get_project_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def bootstrap() -> Path:
    root = get_project_root()
    os.chdir(root)

    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

    from dotenv import load_dotenv

    env_path = root / ".env"
    if env_path.exists():
        load_dotenv(env_path, override=True)

    return root
