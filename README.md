# Decentralized Physical Infrastructure Network (DePIN) for Distributed Compute

<img width="1920" height="1156" alt="client_node" src="https://github.com/user-attachments/assets/48e4e534-7046-43c9-9a5a-bf0aa9a9412d" />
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
<img width="1920" height="1156" alt="client_node" src="https://github.com/user-attachments/assets/9a079574-f739-430b-a718-f921f716508a" />

### 2. Swarm Client Discovery & Routing
*The dispatcher client dynamically discovers active nodes on the network, calculates latency, and routes the task.*
<br>
<img width="1920" height="1156" alt="client_node" src="https://github.com/user-attachments/assets/ec06be0b-16d3-4d5b-a871-ca999d035a37" />

### 3. Node Task Handling
*The provider node receives the incoming compute request from the dispatcher.*
<br>
![Node Server Request Handling](NODE_SERVER_0.png)
<img width="1444" height="792" alt="provider_node2" src="https://github.com/user-attachments/assets/4b993fb3-2a91-485e-9b4b-49d7da355fa6" />

### 4. Execution & Verification
*The node executes the Dockerized task and generates the output to be hashed for the ZK-Receipt.*
<br>
![Node Execution Logs](NODE_SERVER_1.png)
<img width="1444" height="792" alt="provider_node3" src="https://github.com/user-attachments/assets/c00f3851-4816-47e0-a9e2-0b61683448eb" />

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
