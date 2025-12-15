from system_monitor import SystemMonitor
import time
import sys

node_id = sys.argv[1] if len(sys.argv) > 1 else "h1"
monitor = SystemMonitor(node_id)

print(f"Monitoring {node_id}...")

while True:
    monitor.save_for_jade(node_id)
    time.sleep(5)
