"""
MacChargeSentinel - macOS battery guardian utility.

A lightweight macOS utility that monitors battery levels, shows warnings,
and optionally auto-shutdowns your Mac when battery is critically low.
"""

__version__ = "1.0.0"
__author__ = "MacChargeSentinel Team"

from .config import Config
from .monitor import BatteryMonitor, BatteryStatus
from .notifier import Notifier
from .ui import SettingsWindow, SystemTray

__all__ = [
    'Config',
    'BatteryMonitor', 
    'BatteryStatus',
    'Notifier',
    'SettingsWindow',
    'SystemTray'
] 