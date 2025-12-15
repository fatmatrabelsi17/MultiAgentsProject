import socket
import time
import argparse
import sys
import random

def generate_data(size_mb):
    """
    Génère des données aléatoires
    """
    return random.randbytes(size_mb * 1024 * 1024)

def bandwidth_client(server_ip, port, rate_mbps, duration):
    """
    Client qui envoie des données à un serveur
    
    Args:
        server_ip: IP du serveur
        port: Port du serveur
        rate_mbps: Débit cible en Mbps
        duration: Durée en secondes
    """
    print(f"=== Client Bandwidth ===")
    print(f"Serveur: {server_ip}:{port}")
    print(f"Débit cible: {rate_mbps} Mbps")
    print(f"Durée: {duration} secondes")
    
    try:
        # Connexion au serveur
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((server_ip, port))
        print(f" Connecté au serveur")
        
        # Calculer la taille des paquets
        bytes_per_second = (rate_mbps * 1024 * 1024) // 8
        chunk_size = 65536  # 64 KB par chunk
        chunks_per_second = bytes_per_second // chunk_size
        sleep_time = 1.0 / chunks_per_second if chunks_per_second > 0 else 0
        
        print(f" Envoi de {bytes_per_second / (1024*1024):.2f} MB/s")
        
        # Envoyer des données
        start_time = time.time()
        total_sent = 0
        
        while time.time() - start_time < duration:
            data = random.randbytes(chunk_size)
            sock.sendall(data)
            total_sent += chunk_size
            
            if sleep_time > 0:
                time.sleep(sleep_time)
            
            # Affichage progression toutes les 5 secondes
            if int(time.time() - start_time) % 5 == 0:
                elapsed = time.time() - start_time
                rate = (total_sent / elapsed) / (1024 * 1024)
                print(f" {elapsed:.0f}s - {total_sent/(1024*1024):.2f} MB envoyés ({rate:.2f} MB/s)")
        
        sock.close()
        total_mb = total_sent / (1024 * 1024)
        actual_rate = total_mb / duration
        print(f" Terminé: {total_mb:.2f} MB envoyés ({actual_rate:.2f} MB/s)")
        
    except Exception as e:
        print(f" Erreur: {e}")
        sys.exit(1)

def bandwidth_server(port, duration):
    """
    Serveur qui reçoit les données
    """
    print(f"=== Serveur Bandwidth ===")
    print(f"Port: {port}")
    print(f"Durée: {duration} secondes")
    
    try:
        # Créer le socket serveur
        server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_sock.bind(('0.0.0.0', port))
        server_sock.listen(1)
        
        print(f" Serveur en écoute sur le port {port}")
        print(" En attente de connexion...")
        
        # Accepter une connexion
        conn, addr = server_sock.accept()
        print(f" Connexion reçue de {addr}")
        
        # Recevoir les données
        start_time = time.time()
        total_received = 0
        
        while time.time() - start_time < duration:
            data = conn.recv(65536)
            if not data:
                break
            total_received += len(data)
            
            # Affichage progression
            if int(time.time() - start_time) % 5 == 0:
                elapsed = time.time() - start_time
                rate = (total_received / elapsed) / (1024 * 1024)
                print(f"[←] {elapsed:.0f}s - {total_received/(1024*1024):.2f} MB reçus ({rate:.2f} MB/s)")
        
        conn.close()
        server_sock.close()
        
        total_mb = total_received / (1024 * 1024)
        actual_rate = total_mb / (time.time() - start_time)
        print(f"[✓] Terminé: {total_mb:.2f} MB reçus ({actual_rate:.2f} MB/s)")
        
    except Exception as e:
        print(f"[✗] Erreur: {e}")
        sys.exit(1)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Générateur de charge réseau')
    parser.add_argument('mode', choices=['server', 'client'],
                        help='Mode: server ou client')
    parser.add_argument('-p', '--port', type=int, default=5555,
                        help='Port (défaut: 5555)')
    parser.add_argument('-s', '--server', type=str,
                        help='IP du serveur (mode client uniquement)')
    parser.add_argument('-r', '--rate', type=int, default=5,
                        help='Débit en Mbps (mode client, défaut: 5)')
    parser.add_argument('-d', '--duration', type=int, default=60,
                        help='Durée en secondes (défaut: 60)')
    
    args = parser.parse_args()
    
    try:
        if args.mode == 'server':
            bandwidth_server(args.port, args.duration)
        else:  # client
            if not args.server:
                print("[✗] Erreur: IP du serveur requis en mode client (-s)")
                sys.exit(1)
            bandwidth_client(args.server, args.port, args.rate, args.duration)
    except KeyboardInterrupt:
        print("\n[!] Interruption par l'utilisateur")
        sys.exit(0)
