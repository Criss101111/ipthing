# IP Scanner - GUI & CLI

A professional network IP scanner with both a beautiful graphical interface and command-line tool.

## Features

### GUI Version (`ip_scanner_gui.py`)
- **Modern PyQt6 Interface** - Clean dark mode design, easy on the eyes
- **Real-time Progress** - Visual progress bar updates as scan progresses
- **Results Table** - Color-coded display (green for online, gray for offline)
- **Port Scanning** - Optionally scan 14 common ports on online hosts:
  - Web Services: HTTP (80), HTTPS (443)
  - Remote Access: SSH (22), Telnet (23), RDP (3389)
  - Email: SMTP (25), POP3 (110), IMAP (143)
  - Databases: MySQL (3306), PostgreSQL (5432), MongoDB (27017)
  - Other: DNS (53), FTP (21), Redis (6379)
- **Configurable Settings**:
  - Network CIDR address (e.g., 192.168.1.0/24)
  - Ping timeout (1-10 seconds)
  - Concurrent workers (1-500)
  - Toggle port scanning on/off
- **Live Results** - Hosts and their open ports appear as they're discovered
- **Status Updates** - Real-time scan status and summary statistics
- **Non-blocking UI** - Scan runs in background thread
- **Cancel Support** - Stop scan at any time

### CLI Version (`ip_scanner.py`)
- Command-line interface for automation and scripting
- Concurrent network scanning with configurable workers
- CIDR notation support for flexible network ranges

## Installation

1. **Install Python 3.8+**

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

## Usage

### GUI Application

Run the graphical interface:
```bash
python ip_scanner_gui.py
```

Then:
1. Enter a network in CIDR notation (default: `192.168.1.0/24`)
2. Adjust timeout and worker settings if needed
3. Check "Scan Ports" if you want to scan for open ports on online hosts
4. Click "Start Scan"
5. View results in real-time - IP addresses and open ports appear in the table
6. Click "Cancel Scan" to stop if needed

### CLI Application

```bash
python ip_scanner.py 192.168.1.0/24
```

Options:
- `--workers N` - Number of concurrent ping operations (default: 50)
- `--timeout N` - Ping timeout in seconds (default: 2)

Examples:
```bash
# Scan a /24 network
python ip_scanner.py 192.168.1.0/24

# Scan with more workers for faster results
python ip_scanner.py 10.0.0.0/25 --workers 100

# Scan a single host
python ip_scanner.py 192.168.1.1/32
```

## Requirements

- **Python**: 3.8 or higher
- **PyQt6**: For GUI application
- **ping**: Command-line utility (pre-installed on Windows, macOS, and Linux)

## How It Works

### IP Discovery
1. Parses the CIDR network address
2. Generates all IP addresses in the range
3. Spawns concurrent workers to ping each IP
4. Collects results and displays online hosts

### Port Scanning (GUI only)
When "Scan Ports" is enabled:
1. For each online host, attempts TCP connections to 14 common ports
2. Uses socket timeout (half of ping timeout) for fast scanning
3. Displays open ports for each host in the results table
4. Updates in real-time as ports are discovered

## Performance Tips

- **Small networks** (/27 and larger): Use default 50 workers
- **Large networks** (/24 and smaller): Increase workers to 100-200 for faster scans
- **Slow networks**: Increase timeout value (default 2 seconds)
- **Fast networks**: Decrease timeout to 1 second for quicker results
- **Port scanning**: Disable if scanning large networks to speed up discovery

## License

MIT
