"""
Main entry point for MacChargeSentinel.

Initializes the application and coordinates all components.
"""

import sys
import signal

from config import Config
from monitor import BatteryMonitor
from ui import MacChargeSentinelApp


def signal_handler(signum, frame):
    """Handle system signals for graceful shutdown."""
    print(f"\nReceived signal {signum}. Shutting down MacChargeSentinel...")
    sys.exit(0)


def main():
    """Main application entry point."""
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    print("Starting MacChargeSentinel...")
    
    try:
        # Initialize configuration
        config = Config()
        print("Configuration loaded successfully")
        
        # Initialize battery monitor
        monitor = BatteryMonitor(config)
        print("Battery monitor initialized")
        
        # Show initial battery status
        battery_status = monitor.get_battery_status()
        print(f"Current battery: {battery_status.percentage}% ({'Charging' if battery_status.is_charging else 'Discharging'})")
        
        print("MacChargeSentinel is running. Check the menu bar for the battery icon.")
        print("Click the icon to access settings or quit the application.")
        
        # Create and run the pystray application
        app = MacChargeSentinelApp(config, monitor)
        app.run()
        
    except Exception as e:
        print(f"Error starting MacChargeSentinel: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main() 