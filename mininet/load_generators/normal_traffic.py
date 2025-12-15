import requests
import time
import random
import argparse

def simulate_web_browsing(server_url, duration, interval=5):
    """
    Simule une navigation web normale
    """
    print(f"=== Simulation Navigation Web ===")
    print(f"Serveur: {server_url}")
    print(f"Durée: {duration} secondes")
    print(f"Intervalle: {interval} secondes entre requêtes")
    
    start_time = time.time()
    request_count = 0
    
    while time.time() - start_time < duration:
        try:
            # Simuler une requête HTTP
            response = requests.get(server_url, timeout=5)
            request_count += 1
            
            if response.status_code == 200:
                print(f" Requête {request_count}: {len(response.content)} bytes")
            else:
                print(f" Requête {request_count}: Code {response.status_code}")
            
            # Attendre un intervalle aléatoire
            wait_time = interval + random.uniform(-2, 2)
            time.sleep(max(1, wait_time))
            
        except Exception as e:
            print(f" Erreur requête {request_count + 1}: {e}")
            time.sleep(interval)
    
    elapsed = time.time() - start_time
    print(f"\n Terminé: {request_count} requêtes en {elapsed:.0f}s")
    print(f"    Moyenne: {request_count/elapsed:.2f} req/s")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Générateur de trafic normal')
    parser.add_argument('-u', '--url', type=str, default='http://10.0.0.100:8080',
                        help='URL du serveur (défaut: http://10.0.0.100:8080)')
    parser.add_argument('-d', '--duration', type=int, default=60,
                        help='Durée en secondes (défaut: 60)')
    parser.add_argument('-i', '--interval', type=int, default=5,
                        help='Intervalle entre requêtes (défaut: 5s)')
    
    args = parser.parse_args()
    
    try:
        simulate_web_browsing(args.url, args.duration, args.interval)
    except KeyboardInterrupt:
        print("\n Interruption par l'utilisateur")
