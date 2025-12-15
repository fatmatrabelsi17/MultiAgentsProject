CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    node_id TEXT NOT NULL,
    alert_type TEXT NOT NULL, -- CPU_OVERLOAD, BANDWIDTH_SATURATION, MEMORY_HIGH, etc.
    severity TEXT NOT NULL, -- LOW, MEDIUM, HIGH, CRITICAL
    cpu_value REAL,
    bandwidth_value REAL,
    memory_value REAL,
    threshold_exceeded TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    status TEXT DEFAULT 'PENDING', -- PENDING, INVESTIGATING, RESOLVED
    corrective_action TEXT, -- Action appliquée
    resolved_at DATETIME
);

CREATE TABLE IF NOT EXISTS metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    node_id TEXT NOT NULL,
    cpu_percent REAL,
    memory_percent REAL,
    bandwidth_mbps REAL,
    connections_count INTEGER,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS corrective_actions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    alert_id INTEGER,
    node_id TEXT NOT NULL,
    action_type TEXT NOT NULL, -- INVESTIGATE, REDUCE_CPU, LIMIT_BANDWIDTH, KILL_PROCESS, ALERT_ADMIN
    action_result TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (alert_id) REFERENCES alerts(id)
);


CREATE INDEX IF NOT EXISTS idx_alerts_node ON alerts(node_id);
CREATE INDEX IF NOT EXISTS idx_alerts_type ON alerts(alert_type);
CREATE INDEX IF NOT EXISTS idx_alerts_time ON alerts(timestamp);
CREATE INDEX IF NOT EXISTS idx_metrics_node ON metrics(node_id);

CREATE VIEW IF NOT EXISTS alerts_summary AS
SELECT 
    node_id,
    alert_type,
    COUNT(*) as count,
    MAX(timestamp) as last_alert
FROM alerts
GROUP BY node_id, alert_type;
