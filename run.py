#!/usr/bin/env python3
"""
Launcher script for MacChargeSentinel.

Run this script to start the MacChargeSentinel application.
"""

import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

if __name__ == "__main__":
    from main import main
    main() 