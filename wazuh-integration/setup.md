# Wazuh SIEM Local Setup & Integration Guide

This guide explains how to spin up a local Wazuh server, install an agent on a target VM, and configure them to feed our **Kill Chain Analysis Engine**.

## 1. Prerequisites
- **Host**: A machine with at least 8GB RAM and Docker installed.
- **Target VM**: An Ubuntu VM (e.g., VirtualBox) to act as the vulnerable target.
- **Attacker VM**: A Kali Linux VM (optional, but recommended for simulation).

## 2. Install Wazuh Single-Node (Docker)
The easiest way to run Wazuh locally is using their official Docker deployment.

1. Clone the Wazuh Docker repository:
   ```bash
   git clone https://github.com/wazuh/wazuh-docker.git -b v4.7.2
   cd wazuh-docker/single-node
   ```
2. Generate certificates:
   ```bash
   docker-compose -f generate-indexer-certs.yml run --rm generator
   ```
3. Start the Wazuh stack:
   ```bash
   docker-compose up -d
   ```
4. Access the Wazuh Dashboard at `https://localhost`. 
   - **User**: `admin`
   - **Password**: `SecretPassword` (Check `docker-compose.yml` for exact credentials).

## 3. Install Wazuh Agent on Ubuntu Target VM
1. On your Wazuh Dashboard, go to **Wazuh > Agents > Deploy new agent**.
2. Select your OS (Debian/Ubuntu), Architecture, and the Wazuh Server IP (your Host LAN IP).
3. Copy the installation command provided by the dashboard and run it on your Ubuntu VM.
   ```bash
   # Example:
   wget https://packages.wazuh.com/4.x/apt/pool/main/w/wazuh-agent/wazuh-agent_4.7.2-1_amd64.deb && sudo WAZUH_MANAGER='192.168.1.5' dpkg -i ./wazuh-agent_4.7.2-1_amd64.deb
   ```
4. Start the agent:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable wazuh-agent
   sudo systemctl start wazuh-agent
   ```

## 4. Add Custom Rules for Kill Chain Detection
We need specific rules that map common attacks (like nmap or hydra) more accurately so our ML model can assign them to Kill Chain stages.

1. On the Wazuh Dashboard, go to **Management > Rules > Manage Rules**.
2. Click **Custom rules** and edit `local_rules.xml`, OR 
3. (Docker method): Copy the `custom_rules.xml` provided in this directory to your Wazuh Manager container:
   ```bash
   docker cp custom_rules.xml wazuh.manager:/var/ossec/etc/rules/
   docker exec -it wazuh.manager /var/ossec/bin/wazuh-control restart
   ```

## 5. Integrating with our FastAPI Backend
1. Our FastAPI backend (`backend/wazuh_client.py`) polls the Wazuh REST API.
2. If Wazuh is running on localhost, change `WAZUH_API_URL` to `https://localhost:55000`.
3. Update `WAZUH_USER` and `WAZUH_PASS` to match your Wazuh API credentials (usually `wazuh-wui` / `wazuh-wui` or the admin credentials).

> **Note**: For local development, if you skip installing the heavy Wazuh Docker stack, the FastAPI backend will automatically falback to `use_simulator=True` and generate realistic simulated kill chain logs automatically!
