# IP Scanner 
un ip scanner facut in python
## Features:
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
