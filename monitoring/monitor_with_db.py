from system_monitor import SystemMonitor
import sqlite3
import time
import sys
import os

node_id = sys.argv[1] if len(sys.argv) > 1 else "h1"
monitor = SystemMonitor(node_id)
db_path = '../database/agents_monitoring.db'

CPU_THRESHOLD = 80.0
BW_THRESHOLD = 7.0
MEM_THRESHOLD = 85.0

print(f"╔═══════════════════════════════════╗")
print(f"║  MONITORING {node_id.upper():4s}  ║")
print(f"╚═══════════════════════════════════╝")
print()

while True:
    try:
        # 1. Collecter métriques réelles
        metrics = monitor.collect_all_metrics()
        cpu_real = metrics['cpu']
        bw_real = metrics['network']['total_mbps']
        mem = metrics['memory']['percent']
        conn = metrics['connections']['total']
        # 2. Vérifier si des valeurs INJECTÉES existent
        cpu_file = f'/tmp/{node_id}_cpu.txt'
        bw_file = f'/tmp/{node_id}_bw.txt'
        cpu = cpu_real
        bw = bw_real
        injected_cpu = False
        injected_bw = False
        # Si fichier CPU existe ET a été modifié récemment (< 3 sec)
        if os.path.exists(cpu_file):
            file_age = time.time() - os.path.getmtime(cpu_file)
            if file_age < 60:  # Fichier modifié dans les 60 dernières secondes
                try:
                    with open(cpu_file, 'r') as f:
                        injected_value = float(f.read().strip())
                        # Si la valeur est très différente du réel, c'est une injection
                        if abs(injected_value - cpu_real) > 20:
                            cpu = injected_value
                            injected_cpu = True
                except:
                    pass
        # Pareil pour BW
        if os.path.exists(bw_file):
            file_age = time.time() - os.path.getmtime(bw_file)
            if file_age < 60:
                try:
                    with open(bw_file, 'r') as f:
                        injected_value = float(f.read().strip())
                        if abs(injected_value - bw_real) > 2:
                            bw = injected_value
                            injected_bw = True
                except:
                    pass 
        # 3. Écrire pour JADE (utilise les valeurs injectées ou réelles)
        with open(cpu_file, 'w') as f:
            f.write(str(cpu))
        with open(bw_file, 'w') as f:
            f.write(str(bw))
        # === ENREGISTRER EN BDD ===
        conn_db = sqlite3.connect(db_path)
        conn_db.execute('''
            INSERT INTO metrics (node_id, cpu_percent, memory_percent, bandwidth_mbps, connections_count)
            VALUES (?, ?, ?, ?, ?)
        ''', (node_id, cpu, mem, bw, conn))
        conn_db.commit()
        # === DÉTECTER ALERTES ===
        alert_generated = False
        # Alerte CPU
        if cpu > CPU_THRESHOLD:
            severity = 'CRITICAL' if cpu > 95 else 'HIGH'
            conn_db.execute('''
                INSERT INTO alerts (node_id, alert_type, severity, cpu_value, threshold_exceeded)
                VALUES (?, ?, ?, ?, ?)
            ''', (node_id, 'CPU_OVERLOAD', severity, cpu, f'CPU>{CPU_THRESHOLD}%'))
            conn_db.commit()
            alert_generated = True
            marker = " [INJECTÉ]" if injected_cpu else ""
            print(f"[{node_id}] {marker} CPU:{cpu:.1f}% - ALERTE enregistrée (BDD)")
        # Alerte BW
        if bw > BW_THRESHOLD:
            severity = 'CRITICAL' if bw > 9 else 'HIGH'
            conn_db.execute('''
                INSERT INTO alerts (node_id, alert_type, severity, bandwidth_value, threshold_exceeded)
                VALUES (?, ?, ?, ?, ?)
            ''', (node_id, 'BANDWIDTH_SATURATION', severity, bw, f'BW>{BW_THRESHOLD}Mbps'))
            conn_db.commit()
            alert_generated = True
            marker = " [INJECTÉ]" if injected_bw else " "
            print(f"[{node_id}] {marker} BW:{bw:.2f}Mbps - ALERTE enregistrée (BDD)")
        # Alerte Mémoire
        if mem > MEM_THRESHOLD:
            severity = 'HIGH'
            conn_db.execute('''
                INSERT INTO alerts (node_id, alert_type, severity, memory_value, threshold_exceeded)
                VALUES (?, ?, ?, ?, ?)
            ''', (node_id, 'MEMORY_HIGH', severity, mem, f'MEM>{MEM_THRESHOLD}%'))
            conn_db.commit()
            alert_generated = True
            print(f"[{node_id}] MEM:{mem:.1f}% - ALERTE enregistrée (BDD)")
        # Affichage normal
        if not alert_generated:
            markers = ""
            if injected_cpu:
                markers += "[CPU injecté] "
            if injected_bw:
                markers += "[BW injecté] "
            print(f"[{node_id}] ✓ {markers}CPU:{cpu:.1f}% BW:{bw:.2f}Mbps MEM:{mem:.1f}%")
        conn_db.close()
        time.sleep(5)
    except KeyboardInterrupt:
        print(f"\n\n✓ Arrêt monitoring {node_id}")
        break
    except Exception as e:
        print(f"Erreur: {e}")
        time.sleep(5)
