#!/usr/bin/env python3
"""
DePIN Provider Node Server
This script runs on the teammate's PC and acts as a compute provider in the DePIN network.
It provides endpoints for health checks and job execution using Bacalhau.
"""

from flask import Flask, request, jsonify
import subprocess
import random
import time
import socket
import threading
import json

app = Flask(__name__)

def get_local_ip():
    """
    Get the local IPv4 address of the machine.
    Creates a dummy UDP socket to determine the local IP used for network communication.
    """
    try:
        # Create a dummy socket to determine local IP
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            # Connect to a public DNS server (doesn't actually send data)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
        return local_ip
    except Exception:
        # Fallback to localhost if unable to determine IP
        return "127.0.0.1"

def udp_broadcaster():
    """
    Continuously broadcast node information via UDP.
    Runs in an infinite loop, broadcasting node presence every 3 seconds.
    """
    local_ip = get_local_ip()
    broadcast_message = json.dumps({
        "ip": local_ip, 
        "role": "DePIN_Provider"
    })
    
    print(f"Starting UDP broadcaster for node {local_ip}")
    
    while True:
        try:
            # Create UDP socket with broadcast enabled
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp_socket:
                udp_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
                
                # Broadcast message to all network interfaces on port 5005
                udp_socket.sendto(broadcast_message.encode('utf-8'), ('<broadcast>', 5005))
                print(f"Broadcasted: {broadcast_message}")
                
        except Exception as e:
            print(f"UDP broadcast error: {e}")
        
        # Wait 3 seconds before next broadcast
        time.sleep(3)

@app.route('/ping', methods=['GET'])
def ping():
    """
    Health check endpoint for the provider node.
    Returns availability status and node type.
    """
    return jsonify({
        "status": "available",
        "node_type": "Compute Provider"
    })

@app.route('/compute', methods=['POST'])
def compute():
    """
    Execute a Bacalhau job on the provider node.
    Runs the specified Docker command and returns the output.
    """
    try:
        print("Executing Bacalhau job on Provider Node...")
        
        # Run the Bacalhau docker command
        result = subprocess.run(
            [
                "bacalhau", "docker", "run", 
                "--id-only", "--wait", 
                "ubuntu", "--", 
                "sh", "-c", "echo 'DePIN task executed successfully on Provider Node'"
            ],
            capture_output=True,
            text=True,
            timeout=60  # 60 second timeout
        )
        
        if result.returncode == 0:
            output = result.stdout.strip()
            print(f"Bacalhau job completed successfully: {output}")
            return jsonify({"output": output})
        else:
            error_msg = f"Bacalhau job failed: {result.stderr}"
            print(error_msg)
            return jsonify({"output": error_msg}), 500
            
    except FileNotFoundError:
        # Fallback when Bacalhau CLI is not installed
        print("Bacalhau CLI not found, using simulated output...")
        simulated_job_id = f"demo-job-{random.randint(1000, 9999)}"
        simulated_output = f"Simulated Bacalhau job output from Provider Node\nDePIN task executed successfully on Provider Node\nJob ID: {simulated_job_id}"
        print(f"Simulated job completed: {simulated_job_id}")
        return jsonify({"output": simulated_output})
        
    except subprocess.TimeoutExpired:
        error_msg = "Bacalhau job timed out after 60 seconds"
        print(error_msg)
        return jsonify({"output": error_msg}), 500
        
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        print(error_msg)
        return jsonify({"output": error_msg}), 500

@app.route('/status', methods=['GET'])
def status():
    """
    Detailed status endpoint for monitoring.
    """
    return jsonify({
        "node_type": "Compute Provider",
        "status": "running",
        "uptime": time.time(),
        "endpoints": {
            "ping": "GET /ping",
            "compute": "POST /compute",
            "status": "GET /status"
        }
    })

if __name__ == '__main__':
    print("=" * 60)
    print("       DEPIN PROVIDER NODE SERVER")
    print("=" * 60)
    print("Starting UDP Swarm Node...")
    
    # Start UDP broadcaster as daemon thread
    broadcaster_thread = threading.Thread(target=udp_broadcaster, daemon=True)
    broadcaster_thread.start()
    print("UDP broadcaster started (daemon thread)")
    
    print(f"Local IP: {get_local_ip()}")
    print("\nStarting Flask server on 0.0.0.0:5000")
    print("Available endpoints:")
    print("  GET  /ping    - Health check")
    print("  POST /compute - Execute Bacalhau job")
    print("  GET  /status  - Detailed status")
    print("\nUDP Broadcasting:")
    print("  - Broadcasting node presence every 3 seconds")
    print("  - Port: 5005")
    print("  - Message: {'ip': local_ip, 'role': 'DePIN_Provider'}")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=True)
