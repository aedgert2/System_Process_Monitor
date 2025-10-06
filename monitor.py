import psutil
import os
import time
from tabulate import tabulate

def display_processes(sort_by="cpu"):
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
    elif sort_by == "mem":
        processes.sort(key=lambda p: p['memory_percent'], reverse=True)

    table = [[p['pid'], p['name'], f"{p['cpu_percent']:.1f}", f"{p['memory_percent']:.1f}"] for p in processes[:10]]
    print(tabulate(table, headers=["PID", "Name", "CPU %", "Memory %"], tablefmt="pretty"))

def main(): 
    try:
        while True: 
            os.system('clear')
            print("=== System Process Monitor ===")
            display_processes(sort_by="cpu")
            time.sleep(3)
    except KeyboardInterrupt:
        print("\nExiting System Process Monitor.")

if __name__ == "__main__":
    main()