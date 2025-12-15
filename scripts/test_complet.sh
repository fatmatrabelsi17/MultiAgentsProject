#!/bin/bash

echo "================================================"
echo "   SCRIPT DE TEST COMPLET "
echo "================================================"
echo ""

LOAD_DIR="/home/pharah/projet-agents-tp/mininet/load_generators"

echo "✓ Ce script doit être exécuté PENDANT que Mininet tourne"
echo "✓ Lancez d'abord: sudo python3 ~/projet-agents-tp/mininet/scripts/topology.py"
echo ""
read -p "Mininet est-il lancé ? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Lancez d'abord Mininet !"
    exit 1
fi

echo ""
echo "=== TEST 1: Charge CPU (2 processus - normal) ==="
echo "Simulation : Utilisateur légitime faisant du calcul"
python3 "$LOAD_DIR/cpu_stress.py" -i 2 -d 15
echo ""

echo "=== TEST 2: Surcharge CPU (4 processus - anomalie) ==="
echo "Simulation : Processus suspect (minage, malware)"
python3 "$LOAD_DIR/cpu_stress.py" -i 4 -d 15
echo ""

echo "=== TEST 3: Trafic réseau normal ==="
echo "Simulation : Navigation web légitime"
# Démarrer serveur HTTP temporaire
cd /tmp
python3 -m http.server 9999 > /dev/null 2>&1 &
HTTP_PID=$!
sleep 2

python3 "$LOAD_DIR/normal_traffic.py" -u http://127.0.0.1:9999 -d 15 -i 3

kill $HTTP_PID 2>/dev/null
echo ""

echo "================================================"
echo "   TESTS TERMINÉS"
echo "================================================"
echo ""
echo "Pour tester la saturation réseau, utilisez :"
echo "  Terminal 1: python3 $LOAD_DIR/bandwidth_flood.py server -p 5555"
echo "  Terminal 2: python3 $LOAD_DIR/bandwidth_flood.py client -s 127.0.0.1 -p 5555 -r 8 -d 30"

