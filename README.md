# Decentralized Physical Infrastructure Network (DePIN) for Distributed Compute

A lightweight, localized DePIN prototype built for edge computing and IoT environments. This project enables dynamic pooling of idle compute resources across a local network using UDP Multicast discovery, latency-weighted routing, and cryptographic verification.

Built as a Mini Project for the Department of Computer Science and Engineering at Shiv Nadar University Chennai.

## 🚀 Key Features

* **Autonomous Peer Discovery:** Eliminates the need for hardcoded IPs or central registries using UDP Multicast broadcasting (Port 5005).
* **Latency-Weighted Routing:** The dispatcher dynamically pings discovered nodes and routes tasks to the node with the lowest Round-Trip Time (RTT).
* **Verifiable Compute (ZK-Receipts):** Uses SHA-256 cryptographic hashing to generate immutable receipts for job outputs, ensuring data integrity without redundant execution.
* **Isolated Execution:** Leverages Docker containers (via Bacalhau) to securely execute code on provider nodes without compromising the host machine.
* **Reputation Layer:** Includes a Solidity smart contract (`DePIN_Manager.sol`) to manage node trust scores and staking economics.

## 🧠 Architecture: Brain vs. Brawn

The network is split into two primary roles:
1. **The Dispatcher (Brain):** A CLI client that listens for UDP broadcasts, measures network latency, assigns compute tasks, and verifies the cryptographic hashes returned by the workers.
2. **The Provider Node (Brawn):** An autonomous worker that continuously broadcasts its presence to the network and executes incoming Docker workloads via a Flask API.

## 📸 System Execution & Output

Here is the system in action across a local Wi-Fi hotspot:

### 1. Provider Node Initialization
*The provider node spins up its Flask API and begins broadcasting its presence via UDP every 3 seconds.*
<br>
![Provider Node Initialization](PROVIDER_NODE_SERVER.png)

### 2. Swarm Client Discovery & Routing
*The dispatcher client dynamically discovers active nodes on the network, calculates latency, and routes the task.*
<br>
![Swarm Client Discovery](CLIENT.png)

### 3. Node Task Handling
*The provider node receives the incoming compute request from the dispatcher.*
<br>
![Node Server Request Handling](NODE_SERVER_0.png)

### 4. Execution & Verification
*The node executes the Dockerized task and generates the output to be hashed for the ZK-Receipt.*
<br>
![Node Execution Logs](NODE_SERVER_1.png)

## 🛠️ Prerequisites

* Python 3.8+
* `pip install flask requests`
* Bacalhau CLI (Optional: The scripts include a simulation fallback if the Bacalhau Docker engine is not installed on the provider node).

## 💻 How to Run (Local Swarm Demo)

To run this network, connect at least two computers to the same local network (a mobile hotspot is recommended to avoid enterprise firewall restrictions on UDP broadcasts).

**Step 1: Start the Provider Node (Worker)**
On the first machine, start the autonomous node:
```bash
python3 node_server.py