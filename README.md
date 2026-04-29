<h1 align="center">
  <br>
  Cyber Kill Chain Analysis System
  <br>
</h1>

<h4 align="center">A production-ready AI-powered SIEM dashboard for real-time cyber threat monitoring and kill-chain analysis.</h4>

<p align="center">
  <a href="#features">Features</a> •
  <a href="#architecture">Architecture</a> •
  <a href="#installation">Installation</a> •
  <a href="#simulating-attacks">Simulating Attacks</a> •
  <a href="#tech-stack">Tech Stack</a>
</p>

---

## 🎯 Overview
The **Cyber Kill Chain Analysis System** is an advanced Security Information and Event Management (SIEM) visualization tool. It ingests live log data from **Wazuh SIEM**, passes the telemetry through a **Random Forest Machine Learning model**, and dynamically classifies network activity into stages of the *Lockheed Martin Cyber Kill Chain*. 

The system provides SOC analysts with a beautiful, dark-themed React dashboard displaying live websockets of threat feeds, transition probabilities, and actionable defense recommendations.

---

## ✨ Features

- **Live Threat Telemetry**: Real-time WebSocket streaming of SIEM alerts directly to the dashboard.
- **AI-Powered Classification**: Uses `scikit-learn` Random Forest to predict kill chain stages based on synthetic network rules, severity levels, and known IOCs.
- **Wazuh Integration**: Drop-in ready for Wazuh Manager API, or use the built-in standalone simulator for offline demonstrations.
- **Probability Mapping**: Markov-style transition matrices calculate the probability of the attacker moving to the next kill chain stage.
- **Actionable Defense**: Auto-generated containment and remediation steps based on the current attack stage.

---

## 🧠 Architecture

The project is broken into three main microservices:

1. **Frontend (React + Vite)**: A premium glassmorphism dashboard built with Tailwind CSS and Recharts.
2. **Backend (FastAPI)**: An asynchronous Python server handling the Wazuh API client, ML inference, and WebSocket broadcasting.
3. **ML Pipeline (`scikit-learn`)**: Scripts to generate synthetic attack logs and train the classification model used by the backend.

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.9+
- Node.js & npm
- *(Optional)* Docker Desktop (for full Wazuh SIEM deployment)

### ⚡ Quick Start (Using unified startup script)
For Windows users, we provide a unified startup script that builds and launches the entire system automatically:
```bash
.\start_project.bat
```
*(This will install all python and node dependencies, start the FastAPI backend, and launch the Vite dashboard in your browser).*

### 🛠️ Manual Step-by-Step Setup

#### Step 1: Initialize the Machine Learning Model
Before starting the backend, generate the dataset and train the Random Forest model:
```bash
cd ml_models
python train_model.py
```
*(This creates `datasets/attack_logs.csv` and compiles `model.pkl`)*

#### Step 2: Start the Backend (FastAPI)
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

#### Step 3: Start the Frontend (React Dashboard)
```bash
cd frontend
npm install
npm run dev
```

---

## ⚔️ Simulating Attacks

### 1. Built-in Simulator
By default, if you don't have Wazuh installed, the `backend/main.py` is set up with `use_simulator=True`. 
The dashboard will instantly begin streaming simulated Kill Chain progression (e.g., Reconnaissance → Exploitation → C2).

### 2. Live Wazuh Integration
If you are running the actual Wazuh stack:
1. Change `wazuh_client = WazuhSIEMClient(use_simulator=False)` inside `backend/main.py`.
2. From a Kali Linux VM against your monitored target, you can simulate an actual attack:
   - **Reconnaissance**: `nmap -sS <target_ip>`
   - **Exploitation**: `hydra -l root -P rockyou.txt ssh://<target_ip>`
   - **Installation**: Download malicious payloads via `wget`.
   - **Actions on Objectives**: Run prolonged heavy pings or export large archives.

*Please refer to `wazuh-integration/setup.md` for a deeper guide on provisioning a local Docker Wazuh cluster.*

---

## 💻 Tech Stack
- **Frontend**: React, Vite, Tailwind CSS, Recharts, Lucide-React
- **Backend**: Python, FastAPI, WebSockets, Uvicorn, Pydantic
- **Machine Learning**: Scikit-Learn, Pandas, NumPy, Joblib
- **Security Tools**: Wazuh SIEM, Docker

---
<div align="center">
  <i>Developed with ❤️ by Pulkit Tiwari</i>
</div>
