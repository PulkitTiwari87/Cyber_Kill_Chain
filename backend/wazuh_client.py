import requests
import json
import time
import random
from datetime import datetime
from models import WazuhAlert

WAZUH_API_URL = "https://localhost:55000"
WAZUH_USER = "wazuh-wui" # default
WAZUH_PASS = "wazuh-wui" # default

class WazuhSIEMClient:
    def __init__(self, use_simulator=True):
        self.use_simulator = use_simulator
        self.token = None
        self.last_pull_time = int(time.time()) - 3600 # pull last hour initially
        
        if not self.use_simulator:
            self._authenticate()
            
    def _authenticate(self):
        try:
            response = requests.get(
                f"{WAZUH_API_URL}/security/user/authenticate",
                auth=(WAZUH_USER, WAZUH_PASS),
                verify=False # Local self-signed cert
            )
            if response.status_code == 200:
                self.token = response.json()['data']['token']
                print("Successfully authenticated with Wazuh API")
            else:
                print(f"Failed to authenticate with Wazuh API: {response.text}")
                self.use_simulator = True
        except Exception as e:
            print(f"Error connecting to Wazuh API: {e}. Falling back to simulator.")
            self.use_simulator = True

    def fetch_recent_alerts(self):
        if self.use_simulator:
            return self._simulate_alerts()
            
        if not self.token:
            return []
            
        headers = {"Authorization": f"Bearer {self.token}"}
        # Note: Wazuh v4 API uses specific query params. This is simplified.
        # Fetching alerts usually requires hitting the Wazuh Indexer/Elastic backend directly 
        # or using the ossec active responses. Here we query the 'alerts' endpoint simulation.
        # Actual production implementations query the Indexer directly.
        try:
            # Querying the Wazuh API (assuming /alerts or /manager/logs endpoint)
            # In production, this would hit the Wazuh Indexer (OpenSearch) on port 9200 directly
            response = requests.get(
                f"{WAZUH_API_URL}/alerts",
                headers=headers,
                params={"sort": "-timestamp", "limit": 10},
                verify=False,
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                items = data.get("data", {}).get("items", [])
                
                parsed_alerts = []
                for item in items:
                    # Extract standard Wazuh fields safely
                    rule_id = int(item.get("rule", {}).get("id", 0))
                    rule_level = item.get("rule", {}).get("level", 0)
                    rule_desc = item.get("rule", {}).get("description", "Unknown Alert")
                    
                    agent_id = item.get("agent", {}).get("id", "000")
                    agent_name = item.get("agent", {}).get("name", "Unknown-Agent")
                    
                    src_ip = item.get("data", {}).get("srcip", None)
                    if not src_ip:  # Try standard network fields if data.srcip is missing
                        src_ip = item.get("network", {}).get("source", {}).get("ip", None)
                        
                    raw_log = item.get("full_log", "")
                    
                    alert = WazuhAlert(
                        id=str(item.get("id", random.randint(10000, 99999))),
                        timestamp=item.get("timestamp", datetime.utcnow().isoformat() + "Z"),
                        rule_id=rule_id,
                        rule_level=rule_level,
                        rule_description=rule_desc,
                        agent_id=agent_id,
                        agent_name=agent_name,
                        src_ip=src_ip,
                        event_type="network" if src_ip else "other", # Fallback, feature extractor will refine it
                        raw_log=raw_log
                    )
                    parsed_alerts.append(alert)
                
                return parsed_alerts
            else:
                print(f"Failed to fetch real alerts, status: {response.status_code}")
                
        except Exception as e:
            print(f"Error fetching from Wazuh API: {e}")
            
        return []

    def _simulate_alerts(self):
        """Generates random realistic alerts for local testing without a full Wazuh stack."""
        if random.random() < 0.3: # 30% chance no new alerts
            return []
            
        alerts = []
        num_alerts = random.randint(1, 4)
        
        for _ in range(num_alerts):
            # Simulate a kill chain progression over time
            stages = [
                (31101, 4, "web scanner dirbuster", "network", "Reconnaissance"),
                (5710, 8, "sshd: Failed password for root", "auth", "Exploitation"),
                (550, 10, "Integrity checksum changed", "syscheck", "Installation"),
                (100100, 12, "Suricata: ET TROJAN Generic C2", "network", "Command & Control"),
            ]
            stage = random.choice(stages)
            
            malicious_ips = ["192.168.1.100", "45.33.32.156", "10.0.0.50", "8.8.8.8"]
            
            alert = WazuhAlert(
                id=str(random.randint(10000, 99999)),
                timestamp=datetime.utcnow().isoformat() + "Z",
                rule_id=stage[0],
                rule_level=stage[1],
                rule_description=stage[2],
                agent_id="001",
                agent_name="ubuntu-target",
                src_ip=random.choice(malicious_ips),
                event_type=stage[3],
                raw_log=f"Simulated raw log for {stage[2]} from srcip."
            )
            alerts.append(alert)
        return alerts
