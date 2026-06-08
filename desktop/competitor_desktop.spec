# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Competitor Analysis desktop app."""

import sys
from pathlib import Path

PROJECT_ROOT = Path(SPECPATH).resolve().parent

block_cipher = None

a = Analysis(
    [str(PROJECT_ROOT / "desktop" / "main.py")],
    pathex=[str(PROJECT_ROOT)],
    binaries=[],
    datas=[
        (str(PROJECT_ROOT / ".env.example"), "."),
    ],
    hiddenimports=[
        "app",
        "app.config",
        "app.models",
        "app.models.schemas",
        "app.routers",
        "app.routers.api",
        "app.services",
        "app.services.openai_service",
        "app.services.parser_service",
        "app.services.history_service",
        "desktop",
        "desktop.path_setup",
        "desktop.services",
        "desktop.services.backend",
        "desktop.ui",
        "desktop.ui.main_window",
        "desktop.ui.result_renderer",
        "desktop.ui.styles",
        "desktop.ui.workers",
        "pydantic_settings",
        "dotenv",
        "openai",
        "httpx",
        "selenium",
        "selenium.webdriver",
        "selenium.webdriver.chrome",
        "selenium.webdriver.chrome.options",
        "selenium.webdriver.chrome.service",
        "selenium.webdriver.common.by",
        "selenium.webdriver.support",
        "selenium.webdriver.support.ui",
        "selenium.webdriver.support.expected_conditions",
        "undetected_chromedriver",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="CompetitorAnalysis",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)
