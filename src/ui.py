"""
Command-line UI for MacChargeSentinel.

Provides a simple command-line interface for battery monitoring and configuration.
"""

import time
import threading
import signal
import sys
from typing import Optional

from config import Config
from monitor import BatteryMonitor, BatteryStatus
from notifier import Notifier


class MacChargeSentinelApp:
    """Main MacChargeSentinel application with command-line interface."""
    
    def __init__(self, config: Config, monitor: BatteryMonitor):
        """Initialize the command-line application.
        
        Args:
            config: Configuration instance
            monitor: Battery monitor instance
        """
        self.config = config
        self.monitor = monitor
        self.running = False
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def signal_handler(self, signum, frame):
        """Handle system signals for graceful shutdown."""
        print(f"\nReceived signal {signum}. Shutting down MacChargeSentinel...")
        self.running = False
        sys.exit(0)
    
    def show_status(self):
        """Show current battery status."""
        try:
            battery_status = self.monitor.get_battery_status()
            config_data = self.config.get_all()
            
            print("\n" + "="*50)
            print("MacChargeSentinel - Battery Status")
            print("="*50)
            print(f"Battery: {battery_status.percentage}%")
            print(f"Status: {'Charging' if battery_status.is_charging else 'Discharging'}")
            
            if battery_status.time_remaining and not battery_status.is_charging:
                hours = battery_status.time_remaining // 60
                minutes = battery_status.time_remaining % 60
                print(f"Time Remaining: {hours}h {minutes}m")
            
            print("\nConfiguration:")
            print(f"- Warning Threshold: {config_data.get('warning_threshold', 30)}%")
            print(f"- Shutdown Threshold: {config_data.get('shutdown_threshold', 15)}%")
            print(f"- Monitoring Enabled: {config_data.get('enabled', True)}")
            print(f"- Auto-Shutdown Enabled: {config_data.get('confirm_shutdown', False)}")
            print("="*50)
            
        except Exception as e:
            print(f"Error reading battery status: {e}")
    
    def show_settings(self):
        """Show settings and allow configuration."""
        try:
            battery_status = self.monitor.get_battery_status()
            config_data = self.config.get_all()
            
            print("\n" + "="*50)
            print("MacChargeSentinel - Settings")
            print("="*50)
            print(f"Current Battery: {battery_status.percentage}% ({'Charging' if battery_status.is_charging else 'Discharging'})")
            print("\nCurrent Configuration:")
            print(f"1. Warning Threshold: {config_data.get('warning_threshold', 30)}%")
            print(f"2. Shutdown Threshold: {config_data.get('shutdown_threshold', 15)}%")
            print(f"3. Monitoring Enabled: {config_data.get('enabled', True)}")
            print(f"4. Auto-Shutdown Enabled: {config_data.get('confirm_shutdown', False)}")
            print("5. Show Status")
            print("6. Exit Settings")
            print("="*50)
            
            while True:
                try:
                    choice = input("\nEnter your choice (1-6): ").strip()
                    
                    if choice == "1":
                        value = input(f"Enter warning threshold (5-95, current: {config_data.get('warning_threshold', 30)}): ")
                        try:
                            threshold = int(value)
                            if 5 <= threshold <= 95:
                                self.config.set('warning_threshold', threshold)
                                print(f"Warning threshold set to {threshold}%")
                            else:
                                print("Invalid value. Must be between 5 and 95.")
                        except ValueError:
                            print("Invalid input. Please enter a number.")
                    
                    elif choice == "2":
                        value = input(f"Enter shutdown threshold (1-90, current: {config_data.get('shutdown_threshold', 15)}): ")
                        try:
                            threshold = int(value)
                            if 1 <= threshold <= 90:
                                self.config.set('shutdown_threshold', threshold)
                                print(f"Shutdown threshold set to {threshold}%")
                            else:
                                print("Invalid value. Must be between 1 and 90.")
                        except ValueError:
                            print("Invalid input. Please enter a number.")
                    
                    elif choice == "3":
                        current = config_data.get('enabled', True)
                        value = input(f"Enable monitoring? (y/n, current: {current}): ").lower().strip()
                        if value in ['y', 'yes']:
                            self.config.set('enabled', True)
                            print("Monitoring enabled")
                        elif value in ['n', 'no']:
                            self.config.set('enabled', False)
                            print("Monitoring disabled")
                        else:
                            print("Invalid input. Please enter y or n.")
                    
                    elif choice == "4":
                        current = config_data.get('confirm_shutdown', False)
                        print(f"⚠️  WARNING: Auto-shutdown is dangerous and can cause data loss!")
                        value = input(f"Enable auto-shutdown? (y/n, current: {current}): ").lower().strip()
                        if value in ['y', 'yes']:
                            self.config.set('confirm_shutdown', True)
                            print("Auto-shutdown enabled (DANGEROUS!)")
                        elif value in ['n', 'no']:
                            self.config.set('confirm_shutdown', False)
                            print("Auto-shutdown disabled")
                        else:
                            print("Invalid input. Please enter y or n.")
                    
                    elif choice == "5":
                        self.show_status()
                    
                    elif choice == "6":
                        print("Settings saved. Returning to monitoring...")
                        break
                    
                    else:
                        print("Invalid choice. Please enter 1-6.")
                    
                    # Refresh config data
                    config_data = self.config.get_all()
                    
                except KeyboardInterrupt:
                    print("\nSettings cancelled. Returning to monitoring...")
                    break
                    
        except Exception as e:
            print(f"Error in settings: {e}")
    
    def monitor_battery(self):
        """Monitor battery in background thread."""
        while self.running:
            try:
                battery_status = self.monitor.get_battery_status()
                
                # Check thresholds and send notifications
                threshold_results = self.monitor.check_thresholds(battery_status)
                
                if threshold_results['warning_triggered']:
                    Notifier.send_battery_warning(battery_status.percentage)
                    print(f"⚠️  Battery warning sent: {battery_status.percentage}%")
                
                if threshold_results['shutdown_triggered']:
                    Notifier.send_battery_critical(battery_status.percentage)
                    print(f"🚨 Critical battery alert sent: {battery_status.percentage}%")
                
                # Check if shutdown should occur
                if self.monitor.should_shutdown(battery_status):
                    Notifier.send_shutdown_warning(battery_status.percentage)
                    print(f"🔄 Initiating system shutdown due to critical battery: {battery_status.percentage}%")
                    self.initiate_shutdown()
                
            except Exception as e:
                print(f"Error monitoring battery: {e}")
            
            time.sleep(30)  # Update every 30 seconds
    
    def initiate_shutdown(self):
        """Initiate system shutdown."""
        try:
            # Log the shutdown attempt
            print("MacChargeSentinel: Initiating system shutdown due to critical battery level")
            
            # Show notification before shutdown
            Notifier.send_notification(
                "MacChargeSentinel - Shutdown",
                "System will shutdown in 30 seconds due to critical battery level",
                "Connect charger immediately to prevent shutdown"
            )
            
            # Wait 30 seconds then shutdown
            time.sleep(30)
            
            # Execute shutdown command
            import subprocess
            subprocess.run(['sudo', 'shutdown', '-h', 'now'], timeout=10)
        except Exception as e:
            print(f"Failed to initiate shutdown: {e}")
            Notifier.send_notification(
                "MacChargeSentinel - Shutdown Failed",
                "Failed to shutdown system. Please shutdown manually.",
                "Critical battery level reached"
            )
    
    def run(self):
        """Run the application."""
        self.running = True
        
        print("MacChargeSentinel is running in command-line mode.")
        print("Commands:")
        print("  'status' - Show current battery status")
        print("  'settings' - Open settings menu")
        print("  'quit' - Exit the application")
        print("  Ctrl+C - Exit the application")
        
        # Start battery monitoring thread
        monitor_thread = threading.Thread(target=self.monitor_battery, daemon=True)
        monitor_thread.start()
        
        # Show initial status
        self.show_status()
        
        # Main command loop
        while self.running:
            try:
                command = input("\nEnter command (status/settings/quit): ").strip().lower()
                
                if command == "status":
                    self.show_status()
                elif command == "settings":
                    self.show_settings()
                elif command == "quit":
                    print("Shutting down MacChargeSentinel...")
                    self.running = False
                    break
                else:
                    print("Unknown command. Use 'status', 'settings', or 'quit'.")
                    
            except KeyboardInterrupt:
                print("\nShutting down MacChargeSentinel...")
                self.running = False
                break
            except EOFError:
                print("\nShutting down MacChargeSentinel...")
                self.running = False
                break 