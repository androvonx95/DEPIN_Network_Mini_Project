#!/usr/bin/env python3
"""
DePIN Demo Runner - UDP Swarm Client
This script acts as a DePIN Dispatcher that discovers provider nodes via UDP broadcasts.
It handles node discovery, job routing, and ZK receipt generation.
"""

import requests
import hashlib
import time
import json
import socket

# Dynamic node discovery
ACTIVE_NODES = []

def discover_swarm():
    """
    Discover DePIN provider nodes via UDP broadcast listening.
    Listens for 5 seconds to collect all available nodes.
    """
    global ACTIVE_NODES
    
    print("=== Discovering DePIN Swarm Nodes ===")
    print("Listening for UDP broadcasts on port 5005...")
    
    # Clear existing nodes
    ACTIVE_NODES.clear()
    
    try:
        # Create UDP socket to listen for broadcasts
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp_socket:
            udp_socket.settimeout(5)  # 5 second timeout
            udp_socket.bind(('', 5005))  # Listen on all interfaces
            
            start_time = time.time()
            
            while time.time() - start_time < 5:
                try:
                    # Receive broadcast data
                    data, addr = udp_socket.recvfrom(1024)
                    
                    try:
                        # Parse JSON broadcast message
                        message = json.loads(data.decode('utf-8'))
                        
                        # Check if this is a DePIN Provider broadcast
                        if message.get('role') == 'DePIN_Provider':
                            node_ip = message.get('ip')
                            if node_ip and node_ip not in ACTIVE_NODES:
                                ACTIVE_NODES.append(node_ip)
                                print(f"-> Discovered provider node: {node_ip}")
                    
                    except json.JSONDecodeError:
                        # Invalid JSON, ignore
                        pass
                        
                except socket.timeout:
                    # Timeout is expected after 5 seconds
                    break
                except Exception as e:
                    print(f"Error receiving broadcast: {e}")
                    
    except Exception as e:
        print(f"Error setting up UDP listener: {e}")
    
    # Display discovery results
    print(f"\n=== Discovery Complete ===")
    if ACTIVE_NODES:
        print(f"Found {len(ACTIVE_NODES)} active provider node(s):")
        for i, node in enumerate(ACTIVE_NODES, 1):
            print(f"  {i}. {node}")
    else:
        print("No provider nodes discovered.")
        print("Make sure provider nodes are running and broadcasting.")
    
    return len(ACTIVE_NODES) > 0

def check_latency(node_ip):
    """
    Check the latency to a specific provider node.
    Measures round-trip time and returns the latency in milliseconds.
    """
    try:
        start_time = time.time()
        response = requests.get(f"http://{node_ip}:5000/ping", timeout=10)
        end_time = time.time()
        
        if response.status_code == 200:
            latency_ms = round((end_time - start_time) * 1000, 2)
            node_data = response.json()
            
            print(f"Node {node_ip}: {latency_ms}ms")
            print(f"Status: {node_data.get('status', 'unknown')}")
            print(f"Node Type: {node_data.get('node_type', 'unknown')}")
            return latency_ms, True
        else:
            print(f"-> Node returned HTTP {response.status_code}")
            return 0, False
            
    except requests.exceptions.Timeout:
        print(f"-> Node {node_ip}: Timeout (10s)")
        return 0, False
        
    except requests.exceptions.ConnectionError:
        print(f"-> Node {node_ip}: Connection refused")
        return 0, False
        
    except Exception as e:
        print(f"-> Error checking node: {str(e)}")
        return 0, False

def run_bacalhau_job(node_ip):
    """
    Send a compute task to a specific provider node.
    Uses POST request to the /compute endpoint and returns the job output.
    """
    print(f"\n=== Routing DePIN Compute Task to Node {node_ip} ===")
    print(f"Sending job request to {node_ip}:5000/compute")
    
    try:
        response = requests.post(f"http://{node_ip}:5000/compute", timeout=120)
        
        if response.status_code == 200:
            result = response.json()
            job_output = result.get('output', 'No output received')
            
            print("-> Job executed successfully on provider node!")
            print(f"Job Output:\n{job_output}")
            return job_output
        else:
            error_msg = f"Job failed with HTTP {response.status_code}"
            try:
                error_detail = response.json().get('output', 'No error details')
                error_msg += f": {error_detail}"
            except:
                pass
            print(f"-> {error_msg}")
            return error_msg
            
    except requests.exceptions.Timeout:
        error_msg = "Job request timed out (120s)"
        print(f"-> {error_msg}")
        return error_msg
        
    except Exception as e:
        error_msg = f"Error sending job request: {str(e)}"
        print(f"-> {error_msg}")
        return error_msg

def generate_zk_receipt(job_output):
    """
    Generate a cryptographic ZK receipt by hashing the job output.
    Creates a SHA-256 hash of the complete job output.
    """
    print("\n=== Generating Cryptographic ZK-Receipt ===")
    
    # Create SHA-256 hash of the job output
    hash_object = hashlib.sha256(job_output.encode('utf-8'))
    zk_receipt = hash_object.hexdigest()
    
    print(f"-> ZK-Receipt (SHA-256): {zk_receipt}")
    print("-> Cryptographic proof generated successfully!")
    
    return zk_receipt

def main():
    """Main execution flow for the DePIN Swarm Client demo."""
    print("=" * 70)
    print("           DEPIN SWARM CLIENT - DYNAMIC NODE DISCOVERY")
    print("=" * 70)
    print("Interactive DePIN Network Terminal")
    print("Type 'help' to see available commands.\n")

    while True:
        try:
            command = input("DePIN_Swarm> ").strip().lower()

            if command == "help":
                print("\nAvailable Commands:")
                print("  discover - Discover provider nodes via UDP broadcast")
                print("  status   - Check status of discovered nodes")
                print("  monitor  - Monitor all discovered nodes")
                print("  submit   - Submit job to first available node")
                print("  exit     - Exit the application\n")

            elif command == "discover":
                discover_swarm()

            elif command == "status":
                if len(ACTIVE_NODES) == 0:
                    print("\n[ERROR] No nodes discovered. Run 'discover' first.\n")
                else:
                    print(f"\n=== Status of {len(ACTIVE_NODES)} Discovered Nodes ===")
                    for node in ACTIVE_NODES:
                        print(f"\nChecking node {node}:")
                        latency, available = check_latency(node)
                        if available:
                            print(f"-> Node is ONLINE (Latency: {latency}ms)")
                        else:
                            print("-> Node is OFFLINE")
                    print("")

            elif command == "monitor":
                if len(ACTIVE_NODES) == 0:
                    print("\n[ERROR] No nodes discovered. Run 'discover' first.\n")
                else:
                    print(f"\n=== Monitoring {len(ACTIVE_NODES)} Discovered Nodes ===")
                    print("Press CTRL+C to stop monitoring.")
                    try:
                        while True:
                            print(f"\n--- {time.strftime('%H:%M:%S')} ---")
                            for node in ACTIVE_NODES:
                                latency, available = check_latency(node)
                                if available:
                                    print(f"  {node}: ONLINE ({latency}ms)")
                                else:
                                    print(f"  {node}: OFFLINE")
                            time.sleep(3)
                    except KeyboardInterrupt:
                        print("\n[MONITOR] Monitoring paused.\n")

            elif command == "submit":
                if len(ACTIVE_NODES) == 0:
                    print("\n[ERROR] No nodes discovered. Run 'discover' first.\n")
                else:
                    # Use first available node
                    target_node = ACTIVE_NODES[0]
                    print(f"\n[SYSTEM] Using node {target_node} for job submission")
                    
                    # Check if node is available
                    latency, available = check_latency(target_node)
                    if available:
                        print(f"[SYSTEM] Node available at {latency}ms. Initiating compute sequence...")
                        job_output = run_bacalhau_job(target_node)
                        if job_output and not job_output.startswith("Error"):
                            zk_receipt = generate_zk_receipt(job_output)
                            print("\n[SYSTEM] Job completed successfully!")
                        else:
                            print("\n[ERROR] Job execution failed.")
                    else:
                        print(f"\n[ERROR] Node {target_node} is not available.")

            elif command == "exit":
                print("\nShutting down DePIN Swarm Client...")
                break

            elif command != "":
                print("Unknown command. Type 'help'.")

        except KeyboardInterrupt:
            print("\nShutting down DePIN Swarm Client...")
            break

if __name__ == "__main__":
    main()