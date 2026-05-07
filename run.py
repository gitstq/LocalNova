#!/usr/bin/env python3
"""
LocalNova CLI entry point.
轻量级本地开发域名智能管理引擎 - 命令行入口
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

import localnova as _ln

if __name__ == "__main__":
    _ln.main()
