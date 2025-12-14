# MultiAgentsProject

# Détection distribuée d’anomalies CPU et bande passante à l’aide d’agents mobiles

## Description du projet

Ce projet vise à concevoir et implémenter un **système distribué de surveillance et de détection d’anomalies réseau** basé sur une **architecture multi-agents**.  
Il permet de détecter automatiquement des situations anormales telles que :

- la **surcharge CPU**,
- la **saturation de la bande passante**,
- les **attaques distribuées** affectant plusieurs nœuds simultanément.

La solution repose sur l’intégration de **Mininet** pour la simulation réseau, **Python** pour la collecte des métriques système, et **JADE** pour la coordination intelligente entre agents.

---

## Objectifs

- Simuler un réseau local réaliste à l’aide de Mininet
- Surveiller les ressources système (CPU, bande passante)
- Détecter automatiquement des comportements anormaux
- Mettre en œuvre une architecture **multi-agents distribuée**
- Corréler les alertes au niveau central
- Identifier des anomalies locales et des attaques distribuées

---

## Architecture globale

Le système est composé de quatre couches principales :

1. **Couche Réseau (Mininet)**  
   Simulation des hôtes, du switch et des liens réseau

2. **Couche Monitoring (Python)**  
   Collecte des métriques CPU et bande passante à l’aide de `psutil`

3. **Couche Agents (JADE)**  
   - Agents Locaux (AL) : surveillance et détection locale  
   - Agent Serveur Central (ASC) : corrélation et prise de décision

4. **Couche Persistance (MySQL)**  
   Stockage des alertes pour analyse et visualisation

---

## Technologies utilisées

- **Mininet** – Simulation de réseaux virtuels
- **Open vSwitch (OVS)** – Switch virtuel
- **Python 3**
  - `psutil`
  - `numpy`
  - `matplotlib`
- **Java**
- **JADE** – Framework de développement multi-agents
- **MySQL** – Base de données
- **Grafana** – Visualisation des métriques
- **iperf3**, **htop**, **iftop** – Outils de test et monitoring

---

## Structure du projet

```text
.
├── mininet/
│   └── topology.py
├── monitoring/
│   ├── cpu_stress.py
│   └── bandwidth_flood.py
├── agents/
│   ├── LocalAgent.java
│   └── CentralServerAgent.java
├── database/
│   └── schema.sql
├── captures/
│   └── screenshots/
├── report/
│   └── rapport.tex
└── README.md
