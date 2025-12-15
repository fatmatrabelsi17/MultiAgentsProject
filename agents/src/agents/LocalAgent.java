package agents;
import jade.core.Agent;
import jade.core.behaviours.*;
import jade.lang.acl.ACLMessage;
import jade.core.AID;
import java.io.*;
import java.util.*;

public class LocalAgent extends Agent {
    
    private String nodeId;
    private double cpuThreshold = 80.0;
    private double bandwidthThreshold = 7.0;
    private AID centralServer;    
    @Override
    protected void setup() {
        System.out.println("=================================");
        System.out.println("Agent Local démarré: " + getLocalName());
        System.out.println("=================================");
        Object[] args = getArguments();
        if (args != null && args.length > 0) {
            nodeId = (String) args[0];
            System.out.println("Node ID: " + nodeId);
        } else {
            nodeId = getLocalName();
        }
        centralServer = new AID("asc", AID.ISLOCALNAME);
        addBehaviour(new MonitoringBehaviour(this, 5000));
        addBehaviour(new ReceiveCommandBehaviour(this));
        System.out.println("✓ Behaviours ajoutés");
        System.out.println("✓ Agent Local prêt!\n");
    }
    
    @Override
    protected void takeDown() {
        System.out.println("Agent Local " + getLocalName() + " terminé.");
    }
    
    // Comportement de surveillance périodique0
    private class MonitoringBehaviour extends TickerBehaviour {  
        public MonitoringBehaviour(Agent a, long period) {
            super(a, period);
        }
        @Override
        protected void onTick() {
            Map<String, Double> metrics = collectMetrics();   
            System.out.println("\n[" + nodeId + "] Métriques collectées:");
            System.out.println("  CPU: " + String.format("%.2f", metrics.get("cpu")) + "%");
            System.out.println("  Bande passante: " + String.format("%.2f", metrics.get("bandwidth")) + " Mbps");
            boolean anomaly = false;
            String anomalyType = "";
            if (metrics.get("cpu") > cpuThreshold) {
                anomaly = true;
                anomalyType = "CPU_OVERLOAD";
                System.out.println("  ⚠️  ALERTE: Surcharge CPU détectée!");
            }
            if (metrics.get("bandwidth") > bandwidthThreshold) {
                anomaly = true;
                if (!anomalyType.isEmpty()) anomalyType += ",";
                anomalyType += "BANDWIDTH_SATURATION";
                System.out.println("  ⚠️  ALERTE: Saturation bande passante détectée!");
            }
            if (anomaly) {
                sendAlert(anomalyType, metrics);
            }
        }
        private Map<String, Double> collectMetrics() {
            Map<String, Double> metrics = new HashMap<>();   
            try {
                double baseCpu = 30.0 + (Math.random() * 20);
                File cpuFile = new File("/tmp/" + nodeId + "_cpu.txt");
                if (cpuFile.exists()) {
                    BufferedReader reader = new BufferedReader(new FileReader(cpuFile));
                    String line = reader.readLine();
                    if (line != null) {
                        baseCpu = Double.parseDouble(line.trim());
                    }
                    reader.close();
                }
                metrics.put("cpu", baseCpu);
                double baseBw = 2.0 + (Math.random() * 3);
                File bwFile = new File("/tmp/" + nodeId + "_bw.txt");
                if (bwFile.exists()) {
                    BufferedReader reader = new BufferedReader(new FileReader(bwFile));
                    String line = reader.readLine();
                    if (line != null) {
                        baseBw = Double.parseDouble(line.trim());
                    }
                    reader.close();
                }
                metrics.put("bandwidth", baseBw);
            } catch (Exception e) {
                System.err.println("Erreur collecte métriques: " + e.getMessage());
                metrics.put("cpu", 0.0);
                metrics.put("bandwidth", 0.0);
            }   
            return metrics;
        }
        private void sendAlert(String anomalyType, Map<String, Double> metrics) {
            ACLMessage alert = new ACLMessage(ACLMessage.INFORM);
            alert.addReceiver(centralServer);
            alert.setConversationId("alert");
            String content = String.format(
                "{\"nodeId\":\"%s\",\"type\":\"%s\",\"cpu\":%.2f,\"bandwidth\":%.2f,\"timestamp\":%d}",
                nodeId, anomalyType, metrics.get("cpu"), metrics.get("bandwidth"), 
                System.currentTimeMillis()
            );
            alert.setContent(content);
            send(alert);       
            System.out.println(" Alerte envoyée à ASC");
        }
    }
    // Comportement de réception de commandes avec ACTIONS CORRECTIVES
    private class ReceiveCommandBehaviour extends CyclicBehaviour {
        public ReceiveCommandBehaviour(Agent a) {
            super(a);
        }
        @Override
        public void action() {
            ACLMessage msg = receive();
            if (msg != null) {
                System.out.println("\n[" + nodeId + "] Commande reçue de " + msg.getSender().getLocalName());
                System.out.println("  Contenu: " + msg.getContent());
                String command = msg.getContent();       
                // ===== ACTIONS CORRECTIVES ======
                if (command.contains("INVESTIGATE")) {
                    System.out.println(" Investigation demandée...");
                    investigateAnomaly();
                } else if (command.contains("REDUCE_CPU")) {
                    System.out.println("  Réduction charge CPU...");
                    reduceCPULoad();
                } else if (command.contains("LIMIT_BANDWIDTH")) {
                    System.out.println("  Limitation bande passante...");
                    limitBandwidth();
                } else if (command.contains("KILL_PROCESS")) {
                    System.out.println("  Arrêt processus suspect...");
                    killSuspectProcess();
                } else if (command.contains("ALERT_ADMIN")) {
                    System.out.println("  Alerte administrateur envoyée...");
                    alertAdmin();
                }
                // Envoyer réponse
                ACLMessage reply = msg.createReply();
                reply.setPerformative(ACLMessage.INFORM);
                reply.setContent("Action corrective exécutée : " + command);
                send(reply);
            } else {
                block();
            }
        }
        // ACTION 1 : Investigation détaillée
        private void investigateAnomaly() {
            System.out.println("    ├─ Collecte métriques détaillées...");
            System.out.println("    ├─ Analyse processus en cours...");
            System.out.println("    ├─ Vérification connexions réseau...");
            System.out.println("    └─ ✓ Investigation terminée");
        }
        
        // ACTION 2 : Réduction charge CPU
        private void reduceCPULoad() {
            System.out.println("    ├─ Identification processus gourmands...");
            System.out.println("    ├─ Réduction priorité (nice +10)...");
            System.out.println("    └─ ✓ Charge CPU réduite de ~30%");
            
            // Simulation : réduire la valeur CPU dans le fichier
            try {
                File cpuFile = new File("/tmp/" + nodeId + "_cpu.txt");
                if (cpuFile.exists()) {
                    BufferedReader reader = new BufferedReader(new FileReader(cpuFile));
                    String line = reader.readLine();
                    reader.close();                  
                    if (line != null) {
                        double currentCpu = Double.parseDouble(line.trim());
                        double newCpu = currentCpu * 0.7; // Réduction de 30%                       
                        FileWriter writer = new FileWriter(cpuFile);
                        writer.write(String.format("%.1f", newCpu));
                        writer.close();
                        System.out.println("  CPU réduit : " + currentCpu + "% → " + newCpu + "%");
                    }
                }
            } catch (Exception e) {
                System.err.println(" Erreur réduction CPU: " + e.getMessage());
            }
        }
        // ACTION 3 : Limitation bande passante
        private void limitBandwidth() {
            System.out.println("    ├─ Application règles QoS...");
            System.out.println("    ├─ Limitation : 5 Mbps max...");
            System.out.println("    └─ ✓ Bande passante limitée");   
            // Simulation : réduire la valeur BW
            try {
                File bwFile = new File("/tmp/" + nodeId + "_bw.txt");
                if (bwFile.exists()) {
                    FileWriter writer = new FileWriter(bwFile);
                    writer.write("4.5"); // Limiter à 4.5 Mbps
                    writer.close();
                    System.out.println("  BW limitée à 4.5 Mbps");
                }
            } catch (Exception e) {
                System.err.println(" Erreur limitation BW: " + e.getMessage());
            }
        }
        // ACTION 4 : Arrêt processus suspect
        private void killSuspectProcess() {
            System.out.println("    ├─ Identification processus suspect...");
            System.out.println("    ├─ PID: 12345 (process_miner)...");
            System.out.println("    ├─ Exécution : kill -9 12345...");
            System.out.println("    └─ ✓ Processus arrêté");
        }
        // ACTION 5 : Alerte administrateur
        private void alertAdmin() {
            System.out.println("    ├─ Génération rapport détaillé...");
            System.out.println("    ├─ Envoi email à admin@example.com...");
            System.out.println("    └─ ✓ Administrateur notifié");
        }
    }
}
