#!/usr/bin/env python3
"""Launch unified_tcm_massage_system without workspace site-packages shadowing venv."""

from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
VENV_SP = os.path.join(ROOT, ".venv", "Lib", "site-packages")

# Drop cwd / project root from default sys.path so loose numpy/ etc. do not win.
norm_root = os.path.normcase(os.path.abspath(ROOT))
cleaned: list[str] = []
for entry in sys.path:
    if not entry:
        continue
    if os.path.normcase(os.path.abspath(entry)) == norm_root:
        continue
    cleaned.append(entry)

sys.path[:] = cleaned
if os.path.isdir(VENV_SP):
    sys.path.insert(0, VENV_SP)
if ROOT not in sys.path:
    sys.path.insert(1, ROOT)

import uvicorn

import unified_tcm_massage_system as app_module

if __name__ == "__main__":
    port = int(os.environ.get("TCM_UNIFIED_PORT", "8002"))
    uvicorn.run(app_module.app, host="0.0.0.0", port=port)
