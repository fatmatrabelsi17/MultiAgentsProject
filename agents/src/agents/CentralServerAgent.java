package agents;
import jade.core.Agent;
import jade.core.behaviours.*;
import jade.lang.acl.ACLMessage;
import jade.core.AID;
import java.util.*;

public class CentralServerAgent extends Agent {    
    private List<AlertData> alertHistory;
    private Map<String, Integer> alertCounts;
    @Override
    protected void setup() {
        System.out.println("==========================================");
        System.out.println("Agent Serveur Central (ASC) démarré");
        System.out.println("==========================================");
        alertHistory = new ArrayList<>();
        alertCounts = new HashMap<>();
        addBehaviour(new ReceiveAlertsBehaviour(this));
        addBehaviour(new CorrelationBehaviour(this, 10000));
        System.out.println("✓ ASC prêt à recevoir des alertes\n");
    }
    @Override
    protected void takeDown() {
        System.out.println("Agent Serveur Central terminé.");
        System.out.println("Total alertes reçues: " + alertHistory.size());
    }
    private class ReceiveAlertsBehaviour extends CyclicBehaviour {   
        public ReceiveAlertsBehaviour(Agent a) {
            super(a);
        }
        @Override
        public void action() {
            ACLMessage msg = receive();   
            if (msg != null) {
                // Vérifier si c'est une réponse
                if (msg.getPerformative() == ACLMessage.INFORM && msg.getInReplyTo() != null) {
                    System.out.println("\n[ASC] ✓ Réponse reçue de " + msg.getSender().getLocalName());
                    System.out.println("      " + msg.getContent());
                    return;
                }
                
                // Si c'est une alerte
                if (msg.getConversationId() != null && msg.getConversationId().equals("alert")) {
                    System.out.println("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━");
                    System.out.println(" ALERTE REÇUE");
                    System.out.println("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━");
                    System.out.println("De: " + msg.getSender().getLocalName());
                    System.out.println("Contenu: " + msg.getContent());
                    AlertData alert = parseAlert(msg.getContent(), msg.getSender().getLocalName());
                    alertHistory.add(alert);
                    String nodeId = alert.nodeId;
                    alertCounts.put(nodeId, alertCounts.getOrDefault(nodeId, 0) + 1);
                    System.out.println("\n Statistiques:");
                    System.out.println("  Total alertes: " + alertHistory.size());
                    System.out.println("  Alertes " + nodeId + ": " + alertCounts.get(nodeId));
                    // ===== DÉCISION ACTION CORRECTIVE =====
                    int count = alertCounts.get(nodeId);
                    if (count == 1) {
                        // Première alerte : Investigation simple
                        System.out.println("\n ACTION: Investigation");
                        sendCorrectiveAction(msg.getSender(), "INVESTIGATE");
                    } else if (count == 2) {
                        // Deuxième alerte : Action corrective légère
                        if (alert.type.contains("CPU")) {
                            System.out.println("\n ACTION: Réduction charge CPU");
                            sendCorrectiveAction(msg.getSender(), "REDUCE_CPU");
                        } else if (alert.type.contains("BANDWIDTH")) {
                            System.out.println("\n ACTION: Limitation bande passante");
                            sendCorrectiveAction(msg.getSender(), "LIMIT_BANDWIDTH");
                        }
                    } else if (count >= 3) {
                        // Troisième alerte+ : Action forte
                        System.out.println("\n ANOMALIE CRITIQUE détectée sur " + nodeId);
                        System.out.println("  → Actions correctives fortes");
                        sendCorrectiveAction(msg.getSender(), "KILL_PROCESS");
                        sendCorrectiveAction(msg.getSender(), "ALERT_ADMIN");
                    }
                    System.out.println("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n");
                }
            } else {
                block();
            }
        }
        private AlertData parseAlert(String content, String senderId) {
            AlertData alert = new AlertData();
            alert.timestamp = System.currentTimeMillis();   
            try {
                int nodeStart = content.indexOf("\"nodeId\":\"") + 10;
                if (nodeStart > 9) {
                    int nodeEnd = content.indexOf("\"", nodeStart);
                    alert.nodeId = content.substring(nodeStart, nodeEnd);
                } else {
                    alert.nodeId = senderId;
                }
                int typeStart = content.indexOf("\"type\":\"") + 8;
                if (typeStart > 7) {
                    int typeEnd = content.indexOf("\"", typeStart);
                    alert.type = content.substring(typeStart, typeEnd);
                } else {
                    alert.type = "UNKNOWN";
                }
                int tsStart = content.indexOf("\"timestamp\":") + 12;
                if (tsStart > 11) {
                    int tsEnd = content.indexOf(",", tsStart);
                    if (tsEnd == -1) tsEnd = content.indexOf("}", tsStart);
                    String tsStr = content.substring(tsStart, tsEnd).trim();
                    alert.timestamp = Long.parseLong(tsStr);
                }
            } catch (Exception e) {
                System.out.println(" Erreur parsing alerte: " + e.getMessage());
                alert.nodeId = senderId;
                alert.type = "UNKNOWN";
            }
            return alert;
        }
        // Envoie action corrective
        private void sendCorrectiveAction(AID targetAgent, String action) {
            ACLMessage cmd = new ACLMessage(ACLMessage.REQUEST);
            cmd.addReceiver(targetAgent);
            cmd.setContent(action);
            send(cmd);   
            System.out.println(" Action envoyée: " + action);
        }
    }
    private class CorrelationBehaviour extends TickerBehaviour {
        public CorrelationBehaviour(Agent a, long period) {
            super(a, period);
        }
        @Override
        protected void onTick() {
            if (alertHistory.isEmpty()) {
                return;
            }
            System.out.println("\n═══════════════════════════════════");
            System.out.println(" ANALYSE DE CORRÉLATION");
            System.out.println("═══════════════════════════════════");
            long now = System.currentTimeMillis();
            long windowStart = now - 60000;
            List<AlertData> recentAlerts = new ArrayList<>();
            for (AlertData alert : alertHistory) {
                if (alert.timestamp > windowStart) {
                    recentAlerts.add(alert);
                }
            }
            System.out.println("Alertes récentes (60s): " + recentAlerts.size());
            Map<String, Integer> nodeCounts = new HashMap<>();
            for (AlertData alert : recentAlerts) {
                nodeCounts.put(alert.nodeId, nodeCounts.getOrDefault(alert.nodeId, 0) + 1);
            }
            System.out.println("\nRépartition par nœud:");
            for (Map.Entry<String, Integer> entry : nodeCounts.entrySet()) {
                System.out.println("  " + entry.getKey() + ": " + entry.getValue() + " alertes");
                if (entry.getValue() >= 2) {
                    System.out.println(" Anomalie persistante détectée!");
                }
            }
            if (nodeCounts.size() >= 3) {
                System.out.println("\n ALERTE CRITIQUE: Anomalie multi-nœuds détectée!");
                System.out.println("   Possibilité d'attaque distribuée");
            }
            System.out.println("═══════════════════════════════════\n");
        }
    }
    private class AlertData {
        String nodeId;
        String type;
        long timestamp;
    }
}
