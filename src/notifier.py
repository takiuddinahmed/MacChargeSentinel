"""
Notification system for MacChargeSentinel.

Handles macOS native notifications for battery warnings and alerts.
"""

import subprocess
import os
from typing import Optional


class Notifier:
    """macOS notification manager."""
    
    @staticmethod
    def send_notification(
        title: str,
        message: str,
        subtitle: Optional[str] = None,
        sound: Optional[str] = None
    ) -> bool:
        """Send a native macOS notification.
        
        Args:
            title: Notification title
            message: Notification message
            subtitle: Optional subtitle
            sound: Optional sound name (e.g., 'Ping', 'Basso')
            
        Returns:
            True if notification was sent successfully
        """
        try:
            cmd = ['osascript', '-e']
            
            # Build AppleScript for notification
            script = f'''
            display notification "{message}" with title "{title}"
            '''
            
            if subtitle:
                script = f'''
                display notification "{message}" with title "{title}" subtitle "{subtitle}"
                '''
            
            if sound:
                script = f'''
                display notification "{message}" with title "{title}" sound name "{sound}"
                '''
            
            cmd.append(script.strip())
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            return result.returncode == 0
            
        except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.SubprocessError) as e:
            print(f"Failed to send notification: {e}")
            return False
    
    @staticmethod
    def send_battery_warning(percentage: int) -> bool:
        """Send battery warning notification.
        
        Args:
            percentage: Current battery percentage
            
        Returns:
            True if notification was sent successfully
        """
        title = "MacChargeSentinel - Battery Warning"
        message = f"Battery level is low: {percentage}%"
        subtitle = "Consider connecting your charger"
        
        return Notifier.send_notification(title, message, subtitle, "Ping")
    
    @staticmethod
    def send_battery_critical(percentage: int) -> bool:
        """Send critical battery notification.
        
        Args:
            percentage: Current battery percentage
            
        Returns:
            True if notification was sent successfully
        """
        title = "MacChargeSentinel - Critical Battery"
        message = f"Battery critically low: {percentage}%"
        subtitle = "System shutdown may occur soon"
        
        return Notifier.send_notification(title, message, subtitle, "Basso")
    
    @staticmethod
    def send_shutdown_warning(percentage: int) -> bool:
        """Send shutdown warning notification.
        
        Args:
            percentage: Current battery percentage
            
        Returns:
            True if notification was sent successfully
        """
        title = "MacChargeSentinel - Shutdown Warning"
        message = f"Battery at {percentage}% - System will shutdown soon"
        subtitle = "Connect charger immediately to prevent shutdown"
        
        return Notifier.send_notification(title, message, subtitle, "Basso") 