import psutil
import time
import json
from datetime import datetime
import netifaces
import socket

class SystemMonitor:
    """Classe pour surveiller les ressources système"""
    
    def __init__(self, node_id="localhost"):
        self.node_id = node_id
        self.last_net_io = psutil.net_io_counters()
        self.last_check_time = time.time()
    
    def get_cpu_usage(self):
        """Retourne le pourcentage d'utilisation CPU"""
        return psutil.cpu_percent(interval=1)
    
    def get_memory_usage(self):
        """Retourne l'utilisation mémoire"""
        mem = psutil.virtual_memory()
        return {
            'percent': mem.percent,
            'used_mb': mem.used / (1024 * 1024),
            'total_mb': mem.total / (1024 * 1024),
            'available_mb': mem.available / (1024 * 1024)
        }
    
    def get_network_usage(self):
        """Retourne la bande passante utilisée en Mbps"""
        current_net_io = psutil.net_io_counters()
        current_time = time.time()
        
        # Calculer le delta
        time_delta = current_time - self.last_check_time
        bytes_sent_delta = current_net_io.bytes_sent - self.last_net_io.bytes_sent
        bytes_recv_delta = current_net_io.bytes_recv - self.last_net_io.bytes_recv
        
        # Convertir en Mbps
        mbps_sent = (bytes_sent_delta * 8) / (time_delta * 1024 * 1024)
        mbps_recv = (bytes_recv_delta * 8) / (time_delta * 1024 * 1024)
        
        # Mettre à jour
        self.last_net_io = current_net_io
        self.last_check_time = current_time
        
        return {
            'sent_mbps': round(mbps_sent, 2),
            'recv_mbps': round(mbps_recv, 2),
            'total_mbps': round(mbps_sent + mbps_recv, 2)
        }
    
    def get_top_processes(self, n=5):
        """Retourne les N processus les plus gourmands en CPU"""
        processes = []
        
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                processes.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        # Trier par CPU
        processes.sort(key=lambda x: x['cpu_percent'] or 0, reverse=True)
        return processes[:n]
    
    def get_network_connections(self):
        """Retourne le nombre de connexions réseau actives"""
        try:
            connections = psutil.net_connections(kind='inet')
            return {
                'total': len(connections),
                'established': len([c for c in connections if c.status == 'ESTABLISHED']),
                'listen': len([c for c in connections if c.status == 'LISTEN'])
            }
        except psutil.AccessDenied:
            return {'total': 0, 'established': 0, 'listen': 0}
    
    def collect_all_metrics(self):
        """Collecte toutes les métriques"""
        return {
            'node_id': self.node_id,
            'timestamp': datetime.now().isoformat(),
            'cpu': self.get_cpu_usage(),
            'memory': self.get_memory_usage(),
            'network': self.get_network_usage(),
            'top_processes': self.get_top_processes(5),
            'connections': self.get_network_connections()
        }
    
    def save_to_file(self, filename='/tmp/metrics.json'):
        """Sauvegarde les métriques dans un fichier JSON"""
        metrics = self.collect_all_metrics()
        with open(filename, 'w') as f:
            json.dump(metrics, f, indent=2)
        return metrics
    
    def save_for_jade(self, node_id):
        """Sauvegarde pour que JADE puisse lire"""
        metrics = self.collect_all_metrics()
        
        # Fichiers séparés pour JADE
        with open(f'/tmp/{node_id}_cpu.txt', 'w') as f:
            f.write(str(metrics['cpu']))
        
        with open(f'/tmp/{node_id}_bw.txt', 'w') as f:
            f.write(str(metrics['network']['total_mbps']))
        
        return metrics

def main():
    """Fonction principale de test"""
    print("=" * 50)
    print("   MONITORING SYSTÈME")
    print("=" * 50)
    print()
    
    monitor = SystemMonitor("test-node")
    
    print("Collecte des métriques toutes les 5 secondes...")
    print("Appuyez sur Ctrl+C pour arrêter")
    print()
    
    try:
        while True:
            metrics = monitor.collect_all_metrics()
            
            print(f"\n[{metrics['timestamp']}]")
            print(f"CPU: {metrics['cpu']}%")
            print(f"RAM: {metrics['memory']['percent']}% " +
                  f"({metrics['memory']['used_mb']:.0f}/{metrics['memory']['total_mb']:.0f} MB)")
            print(f"Réseau: {metrics['network']['total_mbps']} Mbps " +
                  f"(↑{metrics['network']['sent_mbps']} ↓{metrics['network']['recv_mbps']})")
            print(f"Connexions: {metrics['connections']['established']} établies")
            
            print("\nTop 3 processus:")
            for i, proc in enumerate(metrics['top_processes'][:3], 1):
                print(f"  {i}. {proc['name']}: {proc['cpu_percent']}% CPU")
            
            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\n\nArrêt du monitoring.")

if __name__ == '__main__':
    main()
