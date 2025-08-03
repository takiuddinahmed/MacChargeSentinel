"""
PyQt6 UI for MacChargeSentinel.

Handles the settings window and system tray integration.
"""

import sys
import subprocess
from typing import Optional
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QSpinBox, QCheckBox, QPushButton, QSystemTrayIcon,
    QMenu, QGroupBox, QGridLayout, QMessageBox
)
from PyQt6.QtCore import QTimer, Qt, pyqtSignal
from PyQt6.QtGui import QIcon, QAction

from .config import Config
from .monitor import BatteryMonitor, BatteryStatus
from .notifier import Notifier


class SettingsWindow(QMainWindow):
    """Main settings window for MacChargeSentinel."""
    
    def __init__(self, config: Config, monitor: BatteryMonitor):
        """Initialize settings window.
        
        Args:
            config: Configuration instance
            monitor: Battery monitor instance
        """
        super().__init__()
        self.config = config
        self.monitor = monitor
        self.setup_ui()
        self.load_config()
        
        # Update battery status every 5 seconds
        self.battery_timer = QTimer()
        self.battery_timer.timeout.connect(self.update_battery_display)
        self.battery_timer.start(5000)
        self.update_battery_display()
    
    def setup_ui(self):
        """Setup the user interface."""
        self.setWindowTitle("MacChargeSentinel Settings")
        self.setFixedSize(400, 300)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(20)
        
        # Battery status group
        battery_group = QGroupBox("Current Battery Status")
        battery_layout = QGridLayout(battery_group)
        
        self.battery_percentage_label = QLabel("Loading...")
        self.battery_status_label = QLabel("Loading...")
        self.battery_time_label = QLabel("")
        
        battery_layout.addWidget(QLabel("Percentage:"), 0, 0)
        battery_layout.addWidget(self.battery_percentage_label, 0, 1)
        battery_layout.addWidget(QLabel("Status:"), 1, 0)
        battery_layout.addWidget(self.battery_status_label, 1, 1)
        battery_layout.addWidget(QLabel("Time Remaining:"), 2, 0)
        battery_layout.addWidget(self.battery_time_label, 2, 1)
        
        layout.addWidget(battery_group)
        
        # Settings group
        settings_group = QGroupBox("Battery Monitoring Settings")
        settings_layout = QGridLayout(settings_group)
        
        # Warning threshold
        self.warning_spinbox = QSpinBox()
        self.warning_spinbox.setRange(5, 95)
        self.warning_spinbox.setSuffix("%")
        settings_layout.addWidget(QLabel("Warning Threshold:"), 0, 0)
        settings_layout.addWidget(self.warning_spinbox, 0, 1)
        
        # Shutdown threshold
        self.shutdown_spinbox = QSpinBox()
        self.shutdown_spinbox.setRange(1, 90)
        self.shutdown_spinbox.setSuffix("%")
        settings_layout.addWidget(QLabel("Shutdown Threshold:"), 1, 0)
        settings_layout.addWidget(self.shutdown_spinbox, 1, 1)
        
        # Enable monitoring
        self.enable_checkbox = QCheckBox("Enable Battery Monitoring")
        settings_layout.addWidget(self.enable_checkbox, 2, 0, 1, 2)
        
        # Confirm shutdown
        self.confirm_shutdown_checkbox = QCheckBox("Allow Auto-Shutdown (Dangerous!)")
        self.confirm_shutdown_checkbox.setToolTip(
            "When enabled, system will automatically shutdown when battery reaches critical level"
        )
        settings_layout.addWidget(self.confirm_shutdown_checkbox, 3, 0, 1, 2)
        
        layout.addWidget(settings_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.save_button = QPushButton("Save Settings")
        self.save_button.clicked.connect(self.save_config)
        
        self.refresh_button = QPushButton("Refresh Battery")
        self.refresh_button.clicked.connect(self.update_battery_display)
        
        button_layout.addWidget(self.refresh_button)
        button_layout.addStretch()
        button_layout.addWidget(self.save_button)
        
        layout.addLayout(button_layout)
    
    def load_config(self):
        """Load configuration into UI elements."""
        config_data = self.config.get_all()
        
        self.warning_spinbox.setValue(config_data.get('warning_threshold', 30))
        self.shutdown_spinbox.setValue(config_data.get('shutdown_threshold', 15))
        self.enable_checkbox.setChecked(config_data.get('enabled', True))
        self.confirm_shutdown_checkbox.setChecked(config_data.get('confirm_shutdown', False))
    
    def save_config(self):
        """Save configuration from UI elements."""
        config_data = {
            'warning_threshold': self.warning_spinbox.value(),
            'shutdown_threshold': self.shutdown_spinbox.value(),
            'enabled': self.enable_checkbox.isChecked(),
            'confirm_shutdown': self.confirm_shutdown_checkbox.isChecked()
        }
        
        self.config.update(config_data)
        
        # Show confirmation
        QMessageBox.information(
            self,
            "Settings Saved",
            "Configuration has been saved successfully."
        )
    
    def update_battery_display(self):
        """Update battery status display."""
        try:
            battery_status = self.monitor.get_battery_status()
            
            # Update percentage
            self.battery_percentage_label.setText(f"{battery_status.percentage}%")
            
            # Update status
            if battery_status.is_charging:
                status_text = "Charging"
                self.battery_status_label.setStyleSheet("color: green;")
            else:
                status_text = "Discharging"
                self.battery_status_label.setStyleSheet("color: red;")
            self.battery_status_label.setText(status_text)
            
            # Update time remaining
            if battery_status.time_remaining is not None:
                hours = battery_status.time_remaining // 60
                minutes = battery_status.time_remaining % 60
                time_text = f"{hours}h {minutes}m"
            else:
                time_text = "Calculating..." if not battery_status.is_charging else "N/A"
            self.battery_time_label.setText(time_text)
            
        except Exception as e:
            self.battery_percentage_label.setText("Error")
            self.battery_status_label.setText("Error reading battery")
            self.battery_time_label.setText("")


class SystemTray:
    """System tray icon and menu for MacChargeSentinel."""
    
    def __init__(self, config: Config, monitor: BatteryMonitor, app: QApplication):
        """Initialize system tray.
        
        Args:
            config: Configuration instance
            monitor: Battery monitor instance
            app: QApplication instance
        """
        self.config = config
        self.monitor = monitor
        self.app = app
        self.settings_window: Optional[SettingsWindow] = None
        
        self.setup_tray()
        
        # Update tray every 30 seconds
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_tray)
        self.update_timer.start(30000)
        self.update_tray()
    
    def setup_tray(self):
        """Setup system tray icon and menu."""
        self.tray_icon = QSystemTrayIcon()
        self.tray_icon.setToolTip("MacChargeSentinel")
        
        # Create context menu
        menu = QMenu()
        
        # Battery status action (will be updated)
        self.battery_action = QAction("Battery: Loading...", self.app)
        self.battery_action.setEnabled(False)
        menu.addAction(self.battery_action)
        
        menu.addSeparator()
        
        # Settings action
        settings_action = QAction("Open Settings", self.app)
        settings_action.triggered.connect(self.show_settings)
        menu.addAction(settings_action)
        
        menu.addSeparator()
        
        # Quit action
        quit_action = QAction("Quit", self.app)
        quit_action.triggered.connect(self.app.quit)
        menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(menu)
        self.tray_icon.show()
    
    def update_tray(self):
        """Update tray icon and battery display."""
        try:
            battery_status = self.monitor.get_battery_status()
            
            # Update battery action text
            status_icon = "🔋" if not battery_status.is_charging else "⚡"
            self.battery_action.setText(f"{status_icon} Battery: {battery_status.percentage}%")
            
            # Update tray icon tooltip
            status_text = "Charging" if battery_status.is_charging else "Discharging"
            tooltip = f"MacChargeSentinel\nBattery: {battery_status.percentage}% ({status_text})"
            
            if battery_status.time_remaining and not battery_status.is_charging:
                hours = battery_status.time_remaining // 60
                minutes = battery_status.time_remaining % 60
                tooltip += f"\nTime remaining: {hours}h {minutes}m"
            
            self.tray_icon.setToolTip(tooltip)
            
            # Check thresholds and send notifications
            threshold_results = self.monitor.check_thresholds(battery_status)
            
            if threshold_results['warning_triggered']:
                Notifier.send_battery_warning(battery_status.percentage)
            
            if threshold_results['shutdown_triggered']:
                Notifier.send_battery_critical(battery_status.percentage)
            
            # Check if shutdown should occur
            if self.monitor.should_shutdown(battery_status):
                Notifier.send_shutdown_warning(battery_status.percentage)
                self.initiate_shutdown()
                
        except Exception as e:
            self.battery_action.setText("🔋 Battery: Error")
            self.tray_icon.setToolTip("MacChargeSentinel\nError reading battery status")
    
    def show_settings(self):
        """Show settings window."""
        if self.settings_window is None or not self.settings_window.isVisible():
            self.settings_window = SettingsWindow(self.config, self.monitor)
        
        self.settings_window.show()
        self.settings_window.raise_()
        self.settings_window.activateWindow()
    
    def initiate_shutdown(self):
        """Initiate system shutdown."""
        try:
            # Log the shutdown attempt
            print("MacChargeSentinel: Initiating system shutdown due to critical battery level")
            
            # Execute shutdown command
            subprocess.run(['sudo', 'shutdown', '-h', 'now'], timeout=10)
        except Exception as e:
            print(f"Failed to initiate shutdown: {e}")
            Notifier.send_notification(
                "MacChargeSentinel - Shutdown Failed",
                "Failed to shutdown system. Please shutdown manually.",
                "Critical battery level reached"
            ) 