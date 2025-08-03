"""
Tests for battery monitoring functionality.
"""

import unittest
from unittest.mock import Mock, patch
from src.monitor import BatteryMonitor, BatteryStatus
from src.config import Config


class TestBatteryMonitor(unittest.TestCase):
    """Test cases for BatteryMonitor class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = Config()
        self.monitor = BatteryMonitor(self.config)
    
    def test_battery_status_creation(self):
        """Test BatteryStatus dataclass creation."""
        status = BatteryStatus(
            percentage=50,
            is_charging=False,
            is_plugged=False,
            time_remaining=120
        )
        
        self.assertEqual(status.percentage, 50)
        self.assertFalse(status.is_charging)
        self.assertFalse(status.is_plugged)
        self.assertEqual(status.time_remaining, 120)
    
    @patch('subprocess.run')
    def test_get_battery_status_pmset_success(self, mock_run):
        """Test successful battery status retrieval via pmset."""
        # Mock pmset output
        mock_run.return_value.returncode = 0
        mock_run.return_value.stdout = """
        Now drawing from 'Battery Power'
         -InternalBattery-0 (id=6684771)        50%; discharging; 2:30 remaining present: true
        """
        
        status = self.monitor.get_battery_status()
        
        self.assertEqual(status.percentage, 50)
        self.assertFalse(status.is_charging)
        self.assertFalse(status.is_plugged)
        self.assertEqual(status.time_remaining, 150)  # 2:30 = 150 minutes
    
    @patch('subprocess.run')
    @patch('psutil.sensors_battery')
    def test_get_battery_status_psutil_fallback(self, mock_psutil_battery, mock_run):
        """Test fallback to psutil when pmset fails."""
        # Mock pmset failure
        mock_run.side_effect = FileNotFoundError()
        
        # Mock psutil battery
        mock_battery = Mock()
        mock_battery.percent = 75.0
        mock_battery.power_plugged = True
        mock_battery.secsleft = 3600  # 1 hour
        mock_psutil_battery.return_value = mock_battery
        
        status = self.monitor.get_battery_status()
        
        self.assertEqual(status.percentage, 75)
        self.assertTrue(status.is_charging)
        self.assertTrue(status.is_plugged)
        self.assertEqual(status.time_remaining, 60)  # 3600 seconds = 60 minutes
    
    def test_check_thresholds_warning(self):
        """Test warning threshold detection."""
        # Set warning threshold to 30%
        self.config.set('warning_threshold', 30)
        self.config.set('enabled', True)
        
        # Create battery status at 25% (below warning threshold)
        status = BatteryStatus(percentage=25, is_charging=False, is_plugged=False)
        
        # First check should trigger warning
        results = self.monitor.check_thresholds(status)
        self.assertTrue(results['warning_triggered'])
        self.assertFalse(results['shutdown_triggered'])
        
        # Second check should not trigger (debounced)
        results = self.monitor.check_thresholds(status)
        self.assertFalse(results['warning_triggered'])
        self.assertFalse(results['shutdown_triggered'])
    
    def test_check_thresholds_disabled(self):
        """Test that thresholds are not checked when monitoring is disabled."""
        self.config.set('enabled', False)
        
        status = BatteryStatus(percentage=10, is_charging=False, is_plugged=False)
        results = self.monitor.check_thresholds(status)
        
        self.assertFalse(results['warning_triggered'])
        self.assertFalse(results['shutdown_triggered'])
    
    def test_should_shutdown_conditions(self):
        """Test shutdown decision logic."""
        # Set shutdown threshold to 15%
        self.config.set('shutdown_threshold', 15)
        self.config.set('enabled', True)
        
        # Test case 1: Battery above threshold - should not shutdown
        status = BatteryStatus(percentage=20, is_charging=False, is_plugged=False)
        self.assertFalse(self.monitor.should_shutdown(status))
        
        # Test case 2: Battery below threshold but charging - should not shutdown
        status = BatteryStatus(percentage=10, is_charging=True, is_plugged=True)
        self.assertFalse(self.monitor.should_shutdown(status))
        
        # Test case 3: Battery below threshold, not charging, but confirm_shutdown=False
        status = BatteryStatus(percentage=10, is_charging=False, is_plugged=False)
        self.config.set('confirm_shutdown', False)
        self.assertFalse(self.monitor.should_shutdown(status))
        
        # Test case 4: Battery below threshold, not charging, confirm_shutdown=True
        status = BatteryStatus(percentage=10, is_charging=False, is_plugged=False)
        self.config.set('confirm_shutdown', True)
        self.assertTrue(self.monitor.should_shutdown(status))


if __name__ == '__main__':
    unittest.main() 