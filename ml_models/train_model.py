import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
import joblib
import os

# Create synthetic dataset
np.random.seed(42)
n_samples = 5000

print("Generating synthetic dataset mapping Wazuh logs to Cyber Kill Chain stages...")

def generate_data(n):
    data = []
    for _ in range(n):
        kill_chain = np.random.choice([
            "Reconnaissance", "Weaponization", "Delivery", 
            "Exploitation", "Installation", "Command & Control", "Actions on Objectives"
        ])
        
        if kill_chain == "Reconnaissance":
            rule_id = np.random.randint(31000, 31500) # web scanners / enumeration
            severity = np.random.randint(2, 6)
            event_type = "network"
            ioc_match = np.random.choice([0, 1], p=[0.9, 0.1])
            failures = 0
        elif kill_chain == "Weaponization":
            rule_id = np.random.randint(1000, 2000)
            severity = np.random.randint(3, 7)
            event_type = "syscheck"
            ioc_match = 0
            failures = 0
        elif kill_chain == "Delivery":
            rule_id = np.random.randint(3000, 4000)
            severity = np.random.randint(4, 8)
            event_type = "network"
            ioc_match = np.random.choice([0, 1], p=[0.8, 0.2])
            failures = 0
        elif kill_chain == "Exploitation":
            rule_id = np.random.randint(5700, 5800) # ssh brute force / web exploit
            severity = np.random.randint(5, 10)
            event_type = "auth"
            ioc_match = np.random.choice([0, 1], p=[0.7, 0.3])
            failures = np.random.randint(5, 50)
        elif kill_chain == "Installation":
            rule_id = np.random.randint(550, 600) # syscheck / file added / rootkit
            severity = np.random.randint(7, 12)
            event_type = "syscheck"
            ioc_match = np.random.choice([0, 1], p=[0.5, 0.5])
            failures = 0
        elif kill_chain == "Command & Control":
            rule_id = np.random.randint(100000, 100500) # Suricata or custom network rules
            severity = np.random.randint(10, 15)
            event_type = "network"
            ioc_match = 1
            failures = 0
        elif kill_chain == "Actions on Objectives":
            rule_id = np.random.randint(500, 550) # data exfil / large uploads / lateral movement
            severity = np.random.randint(12, 15)
            event_type = "network"
            ioc_match = np.random.choice([0, 1])
            failures = 0
            
        data.append([rule_id, severity, event_type, ioc_match, failures, kill_chain])
        
    return pd.DataFrame(data, columns=['rule_id', 'severity', 'event_type', 'src_ip_matches_ioc', 'failed_logins_count', 'stage'])

df = generate_data(n_samples)

# Save dataset
dataset_dir = os.path.join(os.path.dirname(__file__), '..', 'datasets')
os.makedirs(dataset_dir, exist_ok=True)
csv_path = os.path.join(dataset_dir, 'attack_logs.csv')
df.to_csv(csv_path, index=False)
print(f"Saved dataset to {csv_path}")

X = df.drop('stage', axis=1)
y = df['stage']

# Preprocessing structure
numeric_features = ['rule_id', 'severity', 'src_ip_matches_ioc', 'failed_logins_count']
categorical_features = ['event_type']

numeric_transformer = Pipeline(steps=[
    ('scaler', StandardScaler())
])

categorical_transformer = Pipeline(steps=[
    ('onehot', OneHotEncoder(handle_unknown='ignore'))
])

preprocessor = ColumnTransformer(
    transformers=[
        ('num', numeric_transformer, numeric_features),
        ('cat', categorical_transformer, categorical_features)
    ])

# Model pipeline wrapping preprocessor and random forest classifier
clf = Pipeline(steps=[('preprocessor', preprocessor),
                      ('classifier', RandomForestClassifier(n_estimators=50, random_state=42))])

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print("Training Machine Learning Classification Model...")
clf.fit(X_train, y_train)
score = clf.score(X_test, y_test)
print(f"Model Accuracy (Score): {score * 100:.2f}%")

model_path = os.path.join(os.path.dirname(__file__), 'model.pkl')
joblib.dump(clf, model_path)
print(f"Model saved to {model_path}")
