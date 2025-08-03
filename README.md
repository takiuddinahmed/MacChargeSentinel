# MacChargeSentinel

A lightweight macOS battery guardian utility built with Python that monitors battery levels, shows warnings, and optionally auto-shutdowns your Mac when battery is critically low.

## Features

- **Real-time Battery Monitoring**: Continuously monitors battery level and charging status
- **Command-Line Interface**: Interactive command-line interface for monitoring and configuration
- **Configurable Thresholds**: Set custom warning and shutdown thresholds
- **Native Notifications**: Sends macOS native notifications for battery warnings
- **Auto-Shutdown Protection**: Optional automatic shutdown when battery reaches critical levels
- **Interactive Settings**: Easy-to-use command-line interface for configuration
- **Persistent Configuration**: Saves settings in JSON format

## Installation

### Prerequisites

- macOS 10.14 or later
- Python 3.8 or later

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd MacChargeSentinel
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python -m src.main
```

## Configuration

The application creates a `config.json` file in the project directory with the following default settings:

```json
{
  "warning_threshold": 30,
  "shutdown_threshold": 15,
  "enabled": true,
  "confirm_shutdown": false
}
```

### Configuration Options

- **warning_threshold**: Battery percentage at which to show warning notification (5-95%)
- **shutdown_threshold**: Battery percentage at which to consider shutdown (1-90%)
- **enabled**: Enable/disable battery monitoring
- **confirm_shutdown**: Allow automatic system shutdown (⚠️ **Dangerous** - use with caution)

## Usage

### Starting the Application

Run the application from the command line:
```bash
python -m src.main
```

The application will:
1. Load configuration from `config.json`
2. Initialize battery monitoring
3. Show current battery status
4. Begin monitoring battery levels in the background

### Command-Line Interface

The application provides an interactive command-line interface with the following commands:
- **`status`**: Show current battery status and configuration
- **`settings`**: Open interactive settings menu
- **`quit`**: Exit the application
- **Ctrl+C**: Exit the application

### Interactive Settings

The interactive settings menu provides:
- **Current Battery Status**: Live display of battery percentage, status, and time remaining
- **Warning Threshold**: Set the percentage for battery warnings
- **Shutdown Threshold**: Set the percentage for shutdown consideration
- **Enable Monitoring**: Toggle battery monitoring on/off
- **Allow Auto-Shutdown**: Enable automatic shutdown (dangerous!)

## Safety Features

- **Development Mode**: Auto-shutdown is disabled by default (`confirm_shutdown: false`)
- **Charging Protection**: No warnings or shutdowns when connected to power
- **Debounced Notifications**: Prevents notification spam
- **Graceful Shutdown**: Proper signal handling for clean exits

## Project Structure

```
MacChargeSentinel/
├── src/
│   ├── main.py            # Application entry point
│   ├── ui.py              # Command-line UI components
│   ├── monitor.py         # Battery monitoring logic
│   ├── config.py          # Configuration management
│   ├── notifier.py        # macOS notifications
│   └── __init__.py        # Package initialization
├── tests/
│   └── test_battery_monitor.py  # Unit tests
├── resources/             # Application resources
├── requirements.txt       # Python dependencies
├── config.json           # User configuration (auto-generated)
└── README.md             # This file
```

## Development

### Running Tests

```bash
python -m unittest tests.test_battery_monitor
```

### Code Style

The project follows PEP 8 style guidelines and includes comprehensive docstrings.

## Troubleshooting

### Common Issues

1. **Permission Denied**: The application may need accessibility permissions for notifications
2. **Battery Not Detected**: Desktop Macs without batteries will show 100% charging
3. **Shutdown Fails**: Auto-shutdown requires sudo privileges

### Logs

Check the terminal output for application logs and error messages.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer

⚠️ **Warning**: The auto-shutdown feature can cause data loss if not used carefully. Always ensure your work is saved before enabling this feature.

## Version History

- **v1.0.0**: Initial release with basic battery monitoring and notification features
