import multiprocessing
import time
import argparse
import sys

def cpu_intensive_task(duration):
    """
    Tâche intensive en CPU
    """
    print(f"[CPU] Démarrage de la charge CPU pour {duration} secondes")
    end_time = time.time() + duration
    
    while time.time() < end_time:
        # Calculs mathématiques intensifs
        result = 0
        for i in range(1000000):
            result += i ** 2
            result = result % 1000000
    
    print("[CPU] Charge CPU terminée")

def stress_cpu(intensity=2, duration=60):
    """
    Lance plusieurs processus pour charger le CPU
    
    Args:
        intensity: Nombre de processus (1-8)
        duration: Durée en secondes
    """
    print(f"=== Démarrage Stress CPU ===")
    print(f"Intensité: {intensity} processus")
    print(f"Durée: {duration} secondes")
    print(f"CPU disponibles: {multiprocessing.cpu_count()}")
    
    processes = []
    
    # Lancer les processus
    for i in range(intensity):
        p = multiprocessing.Process(target=cpu_intensive_task, args=(duration,))
        p.start()
        processes.append(p)
        print(f"Processus {i+1}/{intensity} démarré (PID: {p.pid})")
    
    # Attendre la fin
    for p in processes:
        p.join()
    
    print("=== Stress CPU terminé ===")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Générateur de charge CPU')
    parser.add_argument('-i', '--intensity', type=int, default=2,
                        help='Nombre de processus (défaut: 2)')
    parser.add_argument('-d', '--duration', type=int, default=60,
                        help='Durée en secondes (défaut: 60)')
    
    args = parser.parse_args()
    
    try:
        stress_cpu(args.intensity, args.duration)
    except KeyboardInterrupt:
        print("\n[!] Interruption par l'utilisateur")
        sys.exit(0)
