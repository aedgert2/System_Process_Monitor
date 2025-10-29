import sys
import psutil
import platform
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QComboBox, QSpinBox, QTableWidget, QTableWidgetItem, QFrame
)
from PyQt6.QtCore import QTimer, Qt


class ProcessMonitor(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("System Process Monitor")
        self.resize(800, 500)

        # --- Layout Setup ---
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        # --- System Overview Section ---
        self.overview_layout = QHBoxLayout()
        self.layout.addLayout(self.overview_layout)

        self.cpu_label = QLabel()
        self.mem_label = QLabel()
        self.disk_label = QLabel()
        self.net_label = QLabel()

        self.cpu_name = platform.processor() or "Unknown CPU"

        for lbl in [self.cpu_label, self.mem_label, self.disk_label, self.net_label]:
            lbl.setFrameStyle(QFrame.Shape.Panel | QFrame.Shadow.Sunken)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setMinimumWidth(180)
            self.overview_layout.addWidget(lbl)

        # --- Controls Layout ---
        control_layout = QHBoxLayout()
        control_layout.addWidget(QLabel("Sort by:"))

        self.sort_box = QComboBox()
        self.sort_box.addItems(["CPU", "Memory"])
        control_layout.addWidget(self.sort_box)

        control_layout.addWidget(QLabel("Refresh (sec):"))
        self.refresh_spin = QSpinBox()
        self.refresh_spin.setRange(1, 10)
        self.refresh_spin.setValue(3)
        control_layout.addWidget(self.refresh_spin)

        self.layout.addLayout(control_layout)

        # --- Table Setup ---
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["PID", "Name", "CPU %", "Memory %"])
        self.layout.addWidget(self.table)

        # --- Network Initialization ---
        self.last_net_io = psutil.net_io_counters()

        # --- Timer Setup ---
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_all)
        self.timer.start(self.refresh_spin.value() * 1000)
        self.refresh_spin.valueChanged.connect(self.update_timer_interval)

        # Initial update
        self.update_all()

    def update_timer_interval(self):
        self.timer.start(self.refresh_spin.value() * 1000)

    def update_all(self):
        self.update_system_overview()
        self.update_process_table()

    def update_system_overview(self):
        # CPU Usage
        cpu_percent = psutil.cpu_percent()
        self.cpu_label.setText(f"CPU: {self.cpu_name} | Usage: {cpu_percent:.1f}%")

        # Memory Usage
        mem = psutil.virtual_memory()
        used = mem.total - mem.available
        self.mem_label.setText(
            f"Memory: {mem.percent:.1f}% ({used // (1024 ** 3)} / {mem.total // (1024 ** 3)} GB)"
        )

        # Disk Usage
        disk = psutil.disk_usage('/')
        self.disk_label.setText(f"Disk: {disk.percent:.1f}%")

        # Network Usage
        new_net_io = psutil.net_io_counters()
        sent_diff = new_net_io.bytes_sent - self.last_net_io.bytes_sent
        recv_diff = new_net_io.bytes_recv - self.last_net_io.bytes_recv
        self.last_net_io = new_net_io

        interval = self.refresh_spin.value()
        upload = sent_diff / (1024 * 1024 * interval)
        download = recv_diff / (1024 * 1024 * interval)
        self.net_label.setText(f"Net: ↑ {upload:.2f} MB/s | ↓ {download:.2f} MB/s")

    def update_process_table(self):
        sort_by = self.sort_box.currentText().lower()

        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                info = proc.info
                info['cpu_percent'] = info['cpu_percent'] or 0.0
                info['memory_percent'] = info['memory_percent'] or 0.0
                processes.append(info)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass

        if sort_by == "cpu":
            processes.sort(key=lambda p: p['cpu_percent'], reverse=True)
        else:
            processes.sort(key=lambda p: p['memory_percent'], reverse=True)

        top_processes = processes[:10]
        self.table.setRowCount(len(top_processes))

        for row, p in enumerate(top_processes):
            self.table.setItem(row, 0, QTableWidgetItem(str(p['pid'])))
            self.table.setItem(row, 1, QTableWidgetItem(p['name']))
            self.table.setItem(row, 2, QTableWidgetItem(f"{p['cpu_percent']:.1f}"))
            self.table.setItem(row, 3, QTableWidgetItem(f"{p['memory_percent']:.1f}"))

        self.table.resizeColumnsToContents()


def main():
    app = QApplication(sys.argv)
    window = ProcessMonitor()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
