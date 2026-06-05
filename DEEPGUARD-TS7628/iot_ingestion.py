
import asyncio
import random
import uuid
from typing import Dict, Any

class IoTStreamManager:
   
    def __init__(self):
        self.is_streaming = False
        self.packet_queue = asyncio.Queue(maxsize=1000)
        self.devices = [
            'Edge Firewall-01', 
            'Core IDS/IPS', 
            'IoT Gateway-A (Water)', 
            'Endpoint Sentinel (Power)', 
            'Traffic Network Sniffer'
        ]
        self.protocols = ['TCP', 'UDP', 'MQTT', 'CoAP', 'HTTP/2']

    def generate_simulated_packet(self) -> Dict[str, Any]:
        """Generates a highly realistic raw network packet dictionary."""
        device = random.choice(self.devices)
        protocol = random.choice(self.protocols)
        
        # Simulate normal vs abnormal volumetric flow
        is_spike = random.random() > 0.9
        packet_size = random.randint(5000, 15000) if is_spike else random.randint(64, 1500)
        frequency = random.randint(1000, 5000) if is_spike else random.randint(10, 100)
        
        # Generate fake IPs
        src_ip = f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
        dest_ip = f"10.0.{random.randint(1,5)}.{random.randint(10,250)}"

        return {
            "packet_id": str(uuid.uuid4()),
            "timestamp": asyncio.get_event_loop().time(),
            "source_device": device,
            "protocol": protocol,
            "src_ip": src_ip,
            "dest_ip": dest_ip,
            "packet_size": packet_size,
            "frequency": frequency,
            "encrypted": protocol in ['HTTP/2', 'MQTT'],
            "payload_hash": hex(random.getrandbits(128))
        }

    async def start_streaming(self):
        
        self.is_streaming = True
        print("[INGESTION] Establishing connection to Smart City Kafka Topics...")
        await asyncio.sleep(1)
        print("[INGESTION] Stream connected. Consuming telemetry at 10Gbe...")
        
        while self.is_streaming:
            try:
                # Generate a batch of packets
                for _ in range(random.randint(1, 5)):
                    packet = self.generate_simulated_packet()
                    
                    # Non-blocking put into the queue
                    if not self.packet_queue.full():
                        self.packet_queue.put_nowait(packet)
                
                # Simulate network ingestion speed
                await asyncio.sleep(0.5)
                
            except Exception as e:
                print(f"[INGESTION ERROR] Dropped packets due to backpressure: {e}")

    async def get_next_packet(self) -> Dict[str, Any]:
       
        packet = await self.packet_queue.get()
        self.packet_queue.task_done()
        return packet
        
    def stop_streaming(self):
       
        self.is_streaming = False
        print("[INGESTION] Halting telemetry consumption.")