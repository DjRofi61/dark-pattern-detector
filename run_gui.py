"""
Simple launcher script for the GUI
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.detector_gui import launch_gui

if __name__ == '__main__':
    print("=" * 60)
    print("LLM Dark Pattern & Persuasion Detector")
    print("=" * 60)
    print("Launching GUI...")
    print()
    launch_gui()
