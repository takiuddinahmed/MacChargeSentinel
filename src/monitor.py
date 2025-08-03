"""
Battery monitoring for MacChargeSentinel.

Handles battery status polling and threshold monitoring logic.
"""

import subprocess
import psutil
import time
from typing import Dict, Optional, Tuple
from dataclasses import dataclass


@dataclass
class BatteryStatus:
    """Battery status information."""
    percentage: int
    is_charging: bool
    is_plugged: bool
    time_remaining: Optional[int] = None  # minutes, None if charging


class BatteryMonitor:
    """Battery monitoring and threshold management."""
    
    def __init__(self, config):
        """Initialize battery monitor.
        
        Args:
            config: Configuration instance
        """
        self.config = config
        self.last_warning_sent = False
        self.last_shutdown_warning = False
        self.poll_interval = 30  # seconds
    
    def get_battery_status(self) -> BatteryStatus:
        """Get current battery status using macOS native methods.
        
        Returns:
            BatteryStatus object with current battery information
        """
        try:
            # Try macOS native pmset first
            result = subprocess.run(
                ['pmset', '-g', 'batt'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                return self._parse_pmset_output(result.stdout)
        except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.SubprocessError):
            pass
        
        # Fallback to psutil
        return self._get_battery_status_psutil()
    
    def _parse_pmset_output(self, output: str) -> BatteryStatus:
        """Parse pmset output to extract battery information.
        
        Args:
            output: Raw pmset output
            
        Returns:
            BatteryStatus object
        """
        lines = output.strip().split('\n')
        if len(lines) < 2:
            return self._get_battery_status_psutil()
        
        # Parse the battery line (second line)
        battery_line = lines[1]
        
        # Extract percentage
        percentage = 0
        if '%' in battery_line:
            try:
                percentage_str = battery_line.split('%')[0].split()[-1]
                percentage = int(percentage_str)
            except (ValueError, IndexError):
                percentage = 0
        
        # Determine charging status
        is_charging = 'charging' in battery_line.lower() and 'discharging' not in battery_line.lower()
        is_plugged = 'AC Power' in lines[0] or is_charging
        
        # Extract time remaining
        time_remaining = None
        if ':' in battery_line and not is_charging:
            try:
                # Look for time pattern like "2:30 remaining"
                import re
                time_match = re.search(r'(\d+):(\d+)\s+remaining', battery_line)
                if time_match:
                    hours, minutes = map(int, time_match.groups())
                    time_remaining = hours * 60 + minutes
            except (ValueError, IndexError):
                pass
        
        return BatteryStatus(
            percentage=percentage,
            is_charging=is_charging,
            is_plugged=is_plugged,
            time_remaining=time_remaining
        )
    
    def _get_battery_status_psutil(self) -> BatteryStatus:
        """Get battery status using psutil fallback.
        
        Returns:
            BatteryStatus object
        """
        battery = psutil.sensors_battery()
        
        if battery is None:
            # No battery found (desktop Mac or error)
            return BatteryStatus(
                percentage=100,
                is_charging=True,
                is_plugged=True
            )
        
        return BatteryStatus(
            percentage=int(battery.percent),
            is_charging=battery.power_plugged,
            is_plugged=battery.power_plugged,
            time_remaining=int(battery.secsleft / 60) if battery.secsleft > 0 else None
        )
    
    def check_thresholds(self, battery_status: BatteryStatus) -> Dict[str, bool]:
        """Check if battery levels cross configured thresholds.
        
        Args:
            battery_status: Current battery status
            
        Returns:
            Dictionary with threshold check results
        """
        if not self.config.get('enabled', True):
            return {
                'warning_triggered': False,
                'shutdown_triggered': False
            }
        
        warning_threshold = self.config.get('warning_threshold', 30)
        shutdown_threshold = self.config.get('shutdown_threshold', 15)
        
        # Check warning threshold
        warning_triggered = False
        if battery_status.percentage <= warning_threshold and not battery_status.is_charging:
            if not self.last_warning_sent:
                warning_triggered = True
                self.last_warning_sent = True
        elif battery_status.percentage > warning_threshold or battery_status.is_charging:
            self.last_warning_sent = False
        
        # Check shutdown threshold
        shutdown_triggered = False
        if battery_status.percentage <= shutdown_threshold and not battery_status.is_charging:
            if not self.last_shutdown_warning:
                shutdown_triggered = True
                self.last_shutdown_warning = True
        elif battery_status.percentage > shutdown_threshold or battery_status.is_charging:
            self.last_shutdown_warning = False
        
        return {
            'warning_triggered': warning_triggered,
            'shutdown_triggered': shutdown_triggered
        }
    
    def should_shutdown(self, battery_status: BatteryStatus) -> bool:
        """Determine if system should shutdown based on battery level.
        
        Args:
            battery_status: Current battery status
            
        Returns:
            True if shutdown should be initiated
        """
        if not self.config.get('enabled', True):
            return False
        
        if battery_status.is_charging:
            return False
        
        shutdown_threshold = self.config.get('shutdown_threshold', 15)
        confirm_shutdown = self.config.get('confirm_shutdown', False)
        
        return (battery_status.percentage <= shutdown_threshold and 
                confirm_shutdown) 