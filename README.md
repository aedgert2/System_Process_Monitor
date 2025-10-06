# System Process Monitor

A lightweight Python application that displays real-time information about running system processes, including PID, name, CPU usage, and memory usage.  
Built to explore Python’s `psutil` library and process management concepts.

## Features
- Lists top active processes sorted by CPU usage
- Refreshes every 3 seconds automatically
- Cross-platform (macOS, Linux, Windows)
- Clean table output using `tabulate`

## Installation
```bash
pip install psutil tabulate
