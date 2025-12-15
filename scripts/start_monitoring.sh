#!/bin/bash

cd ~/projet-agents-tp/monitoring
source ~/projet-agents-tp/venv/bin/activate

pkill -f monitor_with_db.py

python3 monitor_with_db.py h1 > /tmp/mon_h1.log 2>&1 &
python3 monitor_with_db.py h2 > /tmp/mon_h2.log 2>&1 &
python3 monitor_with_db.py h3 > /tmp/mon_h3.log 2>&1 &
python3 monitor_with_db.py h4 > /tmp/mon_h4.log 2>&1 &

echo "✓ Monitoring démarré pour h1, h2, h3, h4"
