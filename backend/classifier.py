import joblib
import pandas as pd
import os
from models import WazuhAlert

MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'ml_models', 'model.pkl')

class KillChainClassifier:
    def __init__(self):
        self.model = None
        self.load_model()
        
        # Simple local IOC list for simulation
        self.malicious_ips = ["192.168.1.100", "10.0.0.50", "45.33.32.156", "185.15.59.224"]
        
    def load_model(self):
        try:
            if os.path.exists(MODEL_PATH):
                self.model = joblib.load(MODEL_PATH)
                print(f"Loaded Kill Chain model from {MODEL_PATH}")
            else:
                print(f"Warning: Model not found at {MODEL_PATH}. Run train_model.py first! Fallback to heuristics.")
        except Exception as e:
            print(f"Error loading model: {e}")

    def extract_features(self, alert: WazuhAlert):
        """Convert a WazuhAlert into the features the model expects"""
        # Determine event type
        event_type = alert.event_type
        if "sshd" in alert.rule_description.lower() or "authentication" in alert.rule_description.lower():
            event_type = "auth"
        elif "syscheck" in alert.rule_description.lower() or "integrity" in alert.rule_description.lower():
            event_type = "syscheck"
        elif "network" in alert.rule_description.lower() or "connection" in alert.rule_description.lower():
            event_type = "network"

        # Check IOC
        ioc_matched = 1 if alert.src_ip in self.malicious_ips else 0
        
        # Simulate failed logins count based on rule frequency (dummy for now)
        failed_logins = 10 if event_type == "auth" and alert.rule_level > 5 else 0

        # Create DataFrame matching model training
        df = pd.DataFrame([{
            'rule_id': alert.rule_id,
            'severity': alert.rule_level,
            'event_type': event_type,
            'src_ip_matches_ioc': ioc_matched,
            'failed_logins_count': failed_logins
        }])
        
        return df, ioc_matched

    def predict_stage(self, alert: WazuhAlert):
        df, ioc_matched = self.extract_features(alert)
        
        stage = "Unknown"
        probability = 50.0
        
        if self.model:
            try:
                # Predict probability
                probs = self.model.predict_proba(df)[0]
                stage_idx = probs.argmax()
                stage = self.model.classes_[stage_idx]
                probability = probs[stage_idx] * 100
            except Exception as e:
                print(f"Prediction error: {e}")
                stage = self._heuristic_fallback(alert)
        else:
            stage = self._heuristic_fallback(alert)
            probability = 85.0 # static for inference fallback

        return {
            "stage": stage,
            "probability": round(probability, 2),
            "ioc_matched": bool(ioc_matched),
            "recommendation": self.get_recommendation(stage)
        }

    def _heuristic_fallback(self, alert: WazuhAlert):
        rule = alert.rule_id
        if rule >= 31000 and rule < 31500:
            return "Reconnaissance"
        elif rule >= 5700 and rule < 5800:
            return "Exploitation"
        elif rule >= 500 and rule < 600:
            return "Installation"
        return "Unknown"

    def get_recommendation(self, stage: str):
        recs = {
            "Reconnaissance": "Block scanner IP at firewall; implement rate limiting.",
            "Weaponization": "Update endpoint AV signatures; review downloaded payloads.",
            "Delivery": "Block malicious domains; quarantine suspicious emails.",
            "Exploitation": "Enforce MFA immediately; patch vulnerable services.",
            "Installation": "Isolate host from network; analyze dropped files in sandbox.",
            "Command & Control": "Sinkhole C2 domains; restrict outbound traffic.",
            "Actions on Objectives": "Initiate full CIRT protocol; reset all credentials; restore from backup."
        }
        return recs.get(stage, "Monitor activity closely.")
