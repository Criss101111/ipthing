#!/usr/bin/env python3
"""
IP Scanner GUI - A modern, user-friendly network scanner with PyQt6
"""

import sys
import subprocess
import ipaddress
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Tuple
from dataclasses import dataclass

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QSpinBox, QTableWidget, QTableWidgetItem,
    QProgressBar, QMessageBox, QHeaderView, QComboBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QObject
from PyQt6.QtGui import QFont, QColor, QIcon


@dataclass
class ScanResult:
    ip: str
    is_online: bool


class ScanWorker(QObject):
    """Worker thread for performing network scans without blocking the UI"""
    
    progress_updated = pyqtSignal(int)
    host_found = pyqtSignal(str, bool)
    scan_finished = pyqtSignal()
    error_occurred = pyqtSignal(str)
    
    def __init__(self, network: str, timeout: int = 2, max_workers: int = 50):
        super().__init__()
        self.network = network
        self.timeout = timeout
        self.max_workers = max_workers
        self.is_cancelled = False
    
    def ping_host(self, ip: str) -> Tuple[str, bool]:
        """Ping a single host"""
        if self.is_cancelled:
            return ip, False
            
        try:
            param = '-n' if sys.platform == 'win32' else '-c'
            result = subprocess.run(
                ['ping', param, '1', '-w' if sys.platform == 'win32' else '-W', 
                 str(self.timeout * 1000), ip],
                capture_output=True,
                timeout=self.timeout + 1
            )
            return ip, result.returncode == 0
        except (subprocess.TimeoutExpired, Exception):
            return ip, False
    
    def run(self):
        """Execute the network scan"""
        try:
            net = ipaddress.ip_network(self.network, strict=False)
            total_hosts = net.num_addresses
            
            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                futures = {executor.submit(self.ping_host, str(ip)): str(ip) 
                          for ip in net.hosts()}
                
                completed = 0
                for future in as_completed(futures):
                    if self.is_cancelled:
                        executor.shutdown(wait=False)
                        self.scan_finished.emit()
                        return
                        
                    ip, is_online = future.result()
                    completed += 1
                    
                    progress = int((completed / total_hosts) * 100)
                    self.progress_updated.emit(progress)
                    self.host_found.emit(ip, is_online)
            
            self.scan_finished.emit()
        except ValueError as e:
            self.error_occurred.emit(f"Invalid network address: {e}")
            self.scan_finished.emit()
        except Exception as e:
            self.error_occurred.emit(f"Scan error: {e}")
            self.scan_finished.emit()
    
    def cancel(self):
        """Cancel the ongoing scan"""
        self.is_cancelled = True


class IPScannerGUI(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.scan_thread = None
        self.scan_worker = None
        self.online_hosts = []
        self.init_ui()
    
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("IP Scanner")
        self.setGeometry(100, 100, 1000, 700)
        
        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel("Network IP Scanner")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Input section
        input_layout = QHBoxLayout()
        
        # Network input
        input_layout.addWidget(QLabel("Network (CIDR):"))
        self.network_input = QLineEdit()
        self.network_input.setPlaceholderText("e.g., 192.168.1.0/24")
        self.network_input.setText("192.168.1.0/24")
        input_layout.addWidget(self.network_input)
        
        # Timeout
        input_layout.addWidget(QLabel("Timeout (s):"))
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setMinimum(1)
        self.timeout_spin.setMaximum(10)
        self.timeout_spin.setValue(2)
        self.timeout_spin.setMaximumWidth(80)
        input_layout.addWidget(self.timeout_spin)
        
        # Workers
        input_layout.addWidget(QLabel("Workers:"))
        self.workers_spin = QSpinBox()
        self.workers_spin.setMinimum(1)
        self.workers_spin.setMaximum(500)
        self.workers_spin.setValue(50)
        self.workers_spin.setMaximumWidth(80)
        input_layout.addWidget(self.workers_spin)
        
        # Scan button
        self.scan_button = QPushButton("Start Scan")
        self.scan_button.setMinimumHeight(35)
        self.scan_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 5px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        self.scan_button.clicked.connect(self.start_scan)
        input_layout.addWidget(self.scan_button)
        
        layout.addLayout(input_layout)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimumHeight(25)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #ddd;
                border-radius: 5px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
            }
        """)
        layout.addWidget(self.progress_bar)
        
        # Status label
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("color: #666; font-size: 11px;")
        layout.addWidget(self.status_label)
        
        # Results table
        table_label = QLabel("Results")
        table_label_font = QFont()
        table_label_font.setPointSize(12)
        table_label_font.setBold(True)
        table_label.setFont(table_label_font)
        layout.addWidget(table_label)
        
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(2)
        self.results_table.setHorizontalHeaderLabels(["IP Address", "Status"])
        self.results_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.results_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.results_table.setStyleSheet("""
            QTableWidget {
                border: 1px solid #ddd;
                border-radius: 5px;
            }
            QTableWidget::item {
                padding: 5px;
            }
            QHeaderView::section {
                background-color: #f5f5f5;
                padding: 5px;
                border: none;
                font-weight: bold;
            }
        """)
        layout.addWidget(self.results_table)
        
        # Summary label
        self.summary_label = QLabel("0 hosts online out of 0 scanned")
        self.summary_label.setStyleSheet("color: #666; font-size: 11px; margin-top: 10px;")
        layout.addWidget(self.summary_label)
    
    def start_scan(self):
        """Start a new network scan"""
        network = self.network_input.text().strip()
        
        if not network:
            QMessageBox.warning(self, "Input Error", "Please enter a network address in CIDR notation")
            return
        
        # Validate CIDR
        try:
            ipaddress.ip_network(network, strict=False)
        except ValueError:
            QMessageBox.warning(self, "Invalid Network", 
                              f"'{network}' is not a valid CIDR network address.\n"
                              f"Example: 192.168.1.0/24")
            return
        
        # Reset UI
        self.online_hosts = []
        self.results_table.setRowCount(0)
        self.progress_bar.setValue(0)
        self.scan_button.setEnabled(False)
        self.network_input.setEnabled(False)
        self.timeout_spin.setEnabled(False)
        self.workers_spin.setEnabled(False)
        
        # Create worker thread
        self.scan_worker = ScanWorker(
            network,
            timeout=self.timeout_spin.value(),
            max_workers=self.workers_spin.value()
        )
        
        self.scan_thread = QThread()
        self.scan_worker.moveToThread(self.scan_thread)
        
        # Connect signals
        self.scan_worker.progress_updated.connect(self.on_progress)
        self.scan_worker.host_found.connect(self.on_host_found)
        self.scan_worker.scan_finished.connect(self.on_scan_finished)
        self.scan_worker.error_occurred.connect(self.on_error)
        
        self.scan_thread.started.connect(self.scan_worker.run)
        self.scan_thread.start()
        
        self.status_label.setText("Scanning...")
        self.scan_button.setText("Cancel Scan")
        self.scan_button.clicked.disconnect()
        self.scan_button.clicked.connect(self.cancel_scan)
    
    def cancel_scan(self):
        """Cancel the ongoing scan"""
        if self.scan_worker:
            self.scan_worker.cancel()
        self.status_label.setText("Scan cancelled")
    
    def on_progress(self, value: int):
        """Update progress bar"""
        self.progress_bar.setValue(value)
    
    def on_host_found(self, ip: str, is_online: bool):
        """Handle a host scan result"""
        row = self.results_table.rowCount()
        self.results_table.insertRow(row)
        
        # IP Address
        ip_item = QTableWidgetItem(ip)
        ip_item.setFlags(ip_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self.results_table.setItem(row, 0, ip_item)
        
        # Status
        status_item = QTableWidgetItem("✓ Online" if is_online else "✗ Offline")
        status_item.setFlags(status_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        
        if is_online:
            status_item.setForeground(QColor("#4CAF50"))
            self.online_hosts.append(ip)
        else:
            status_item.setForeground(QColor("#999"))
        
        self.results_table.setItem(row, 1, status_item)
    
    def on_scan_finished(self):
        """Handle scan completion"""
        self.scan_thread.quit()
        self.scan_thread.wait()
        
        self.scan_button.setEnabled(True)
        self.network_input.setEnabled(True)
        self.timeout_spin.setEnabled(True)
        self.workers_spin.setEnabled(True)
        
        self.scan_button.setText("Start Scan")
        self.scan_button.clicked.disconnect()
        self.scan_button.clicked.connect(self.start_scan)
        
        total_hosts = self.results_table.rowCount()
        online_count = len(self.online_hosts)
        
        self.status_label.setText(f"Scan complete! Found {online_count} online host(s)")
        self.summary_label.setText(f"{online_count} hosts online out of {total_hosts} scanned")
        self.progress_bar.setValue(100)
    
    def on_error(self, error_msg: str):
        """Handle scan errors"""
        QMessageBox.critical(self, "Scan Error", error_msg)
        self.on_scan_finished()


def main():
    app = QApplication(sys.argv)
    window = IPScannerGUI()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
