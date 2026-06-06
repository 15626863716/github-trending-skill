#!/usr/bin/env python3
"""Backward-compatible wrapper — delegates to github_trending.cli"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from github_trending.cli import main
if __name__ == "__main__": main()
