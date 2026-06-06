#!/usr/bin/env python3
"""
IP Scanner - Scan a network range and report which hosts are online
"""

import subprocess
import sys
import argparse
import ipaddress
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Tuple


def ping_host(ip: str, timeout: int = 2) -> Tuple[str, bool]:
    """
    Ping a single host and return whether it's online.
    
    Args:
        ip: IP address to ping
        timeout: Timeout in seconds
        
    Returns:
        Tuple of (ip_address, is_online)
    """
    try:
        # Use -n on Windows, -c on Unix
        param = '-n' if sys.platform == 'win32' else '-c'
        result = subprocess.run(
            ['ping', param, '1', '-w' if sys.platform == 'win32' else '-W', str(timeout * 1000), ip],
            capture_output=True,
            timeout=timeout + 1
        )
        return ip, result.returncode == 0
    except subprocess.TimeoutExpired:
        return ip, False
    except Exception as e:
        print(f"Error pinging {ip}: {e}", file=sys.stderr)
        return ip, False


def scan_network(network: str, max_workers: int = 50) -> List[str]:
    """
    Scan a network range and return list of online hosts.
    
    Args:
        network: Network in CIDR notation (e.g., 192.168.1.0/24)
        max_workers: Number of concurrent ping operations
        
    Returns:
        List of online IP addresses
    """
    try:
        net = ipaddress.ip_network(network, strict=False)
    except ValueError as e:
        print(f"Invalid network address: {e}", file=sys.stderr)
        sys.exit(1)
    
    online_hosts = []
    total_hosts = net.num_addresses
    
    print(f"Scanning {network} ({total_hosts} hosts)...\n")
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(ping_host, str(ip)): str(ip) for ip in net.hosts()}
        
        completed = 0
        for future in as_completed(futures):
            ip, is_online = future.result()
            completed += 1
            
            if is_online:
                online_hosts.append(ip)
                print(f"[{completed}/{total_hosts}] ✓ {ip} is online")
            else:
                print(f"[{completed}/{total_hosts}] ✗ {ip} is offline", end='\r')
    
    return online_hosts


def main():
    parser = argparse.ArgumentParser(
        description='Scan a network range and report online hosts',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python ip_scanner.py 192.168.1.0/24
  python ip_scanner.py 10.0.0.0/25 --workers 100
  python ip_scanner.py 192.168.1.1/32
        '''
    )
    
    parser.add_argument('network', help='Network in CIDR notation (e.g., 192.168.1.0/24)')
    parser.add_argument('--workers', type=int, default=50, 
                       help='Number of concurrent ping operations (default: 50)')
    parser.add_argument('--timeout', type=int, default=2,
                       help='Ping timeout in seconds (default: 2)')
    
    args = parser.parse_args()
    
    online_hosts = scan_network(args.network, max_workers=args.workers)
    
    print(f"\n\n{'='*50}")
    print(f"Scan Complete - Found {len(online_hosts)} online host(s):")
    print('='*50)
    
    if online_hosts:
        for ip in sorted(online_hosts, key=lambda x: ipaddress.ip_address(x)):
            print(f"  {ip}")
    else:
        print("  (none)")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
