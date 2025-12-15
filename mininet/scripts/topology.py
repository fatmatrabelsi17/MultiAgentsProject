from mininet.net import Mininet
from mininet.node import OVSController
from mininet.cli import CLI
from mininet.log import setLogLevel, info
from mininet.link import TCLink
from mininet.node import OVSSwitch
import time
import os

def cleanup():
    """Nettoyage complet"""
    info('*** Nettoyage\n')
    os.system('sudo pkill -9 ovs-testcontroller > /dev/null 2>&1')
    os.system('sudo mn -c > /dev/null 2>&1')
    time.sleep(1)

def createTopology():
    """Crée la topologie réseau"""
    
    info('*** Création topologie\n')
    
    # Créer réseau avec switch en mode learning
    net = Mininet(
        controller=OVSController,
        switch=OVSSwitch,
        link=TCLink,
        autoSetMacs=True,
        autoStaticArp=True
    )
    
    info('*** Ajout contrôleur\n')
    c0 = net.addController('c0')
    
    info('*** Ajout switch (mode learning)\n')
    # Switch avec apprentissage automatique des adresses MAC
    s1 = net.addSwitch('s1', failMode='standalone')
    
    info('*** Ajout serveur\n')
    server = net.addHost('server', ip='10.0.0.100/24')
    
    info('*** Ajout hôtes h1-h4\n')
    hosts = []
    for i in range(1, 5):
        h = net.addHost(f'h{i}', ip=f'10.0.0.{i}/24')
        hosts.append(h)
    
    info('*** Création liens\n')
    # Serveur <-> Switch : 100 Mbps
    net.addLink(server, s1, cls=TCLink, bw=100, delay='5ms')
    
    # Hôtes <-> Switch : 10 Mbps
    for h in hosts:
        net.addLink(h, s1, cls=TCLink, bw=10, delay='2ms')
    
    info('*** Démarrage\n')
    net.start()
    
    # Attendre que le switch apprenne les adresses
    info('*** Initialisation switch...\n')
    time.sleep(2)
    
    info('*** Test connectivité\n')
    result = net.pingAll()
    
    if result == 0:
        info(' Tous connectés (0% perte)!\n')
    elif result < 20:
        info(f' Connectivité OK ({result}% perte)\n')
    else:
        info(f' Problème connectivité ({result}% perte)\n')
    
    return net, server, hosts

def setupServices(net, server, hosts):
    """Configure services"""
    
    info('\n*** Configuration services\n')
    
    # Serveur HTTP
    server.cmd('cd /tmp && python3 -m http.server 8080 > /tmp/http.log 2>&1 &')
    time.sleep(2)
    
    # Test HTTP
    test = hosts[0].cmd('curl -s -m 2 -o /dev/null -w "%{http_code}" http://10.0.0.100:8080')
    if '200' in test:
        info(' HTTP accessible\n')
    else:
        info(' HTTP: test manuel requis\n')

def displayInfo():
    """Affiche infos"""
    
    print('\n' + '='*70)
    print('*** RÉSEAU MININET OPÉRATIONNEL ***')
    print('='*70)
    
    print('\n CONFIGURATION:')
    print('   Serveur:  10.0.0.100 (HTTP:8080)')
    print('   Hôtes:    10.0.0.1-4 (h1-h4)')
    print('   BW:       Serveur=100Mbps, Hôtes=10Mbps')
    
    print('\n TESTS ESSENTIELS:')
    print('   pingall                     # Vérifier tout')
    print('   h1 ping -c 3 h2             # Test h1→h2')
    print('   h1 ping -c 3 server         # Test h1→serveur')
    print('   h1 curl http://10.0.0.100:8080  # Test HTTP')
    
    print('\n SCÉNARIOS DE TEST:')
    print('\n   SCÉNARIO 1: CPU Normal (h1)')
    print('   xterm h1')
    print('   python3 /home/pharah/projet-agents-tp/mininet/load_generators/cpu_stress.py -i 2 -d 30')
    
    print('\n   SCÉNARIO 2: CPU Surcharge (h2)')
    print('   xterm h2')
    print('   python3 /home/pharah/projet-agents-tp/mininet/load_generators/cpu_stress.py -i 4 -d 30')
    
    print('\n   SCÉNARIO 3: Saturation Bande Passante')
    print('   h3 python3 /home/pharah/projet-agents-tp/mininet/load_generators/bandwidth_flood.py server -p 5555 -d 60 &')
    print('   h4 python3 /home/pharah/projet-agents-tp/mininet/load_generators/bandwidth_flood.py client -s 10.0.0.3 -p 5555 -r 8 -d 60')
    
    print('\n   SCÉNARIO 4: Trafic Normal')
    print('   h1 python3 /home/pharah/projet-agents-tp/mininet/load_generators/normal_traffic.py -d 60 &')
    
    print('\n MONITORING (autre terminal):')
    print('   sudo iftop -i s1-eth1       # Trafic réseau')
    print('   htop                        # CPU système')
    
    print('\n  QUITTER: exit')
    print('='*70 + '\n')

def runTopology():
    """Fonction principale"""
    
    setLogLevel('info')
    cleanup()
    
    try:
        net, server, hosts = createTopology()
        setupServices(net, server, hosts)
        displayInfo()
        CLI(net)
    except Exception as e:
        info(f'\n*** Erreur: {e}\n')
    finally:
        info('\n*** Arrêt\n')
        try:
            net.stop()
        except:
            pass
        cleanup()

if __name__ == '__main__':
    try:
        runTopology()
    except KeyboardInterrupt:
        info('\n*** Interruption\n')
        cleanup()
