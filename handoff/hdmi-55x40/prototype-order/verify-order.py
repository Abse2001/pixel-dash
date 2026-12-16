#!/usr/bin/env python3
"""Verify the DEFAULT normal55x40 single-board packet without panelizing."""
from pathlib import Path
import subprocess,sys
subprocess.run([sys.executable,str(Path(__file__).with_name('build-single-board.py')),'--verify-only'],check=True)
