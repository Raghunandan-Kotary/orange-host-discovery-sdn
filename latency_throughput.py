import random
import statistics
import time

# Simple performance tester
# Simulates request arrivals and service

def simulate(arrival_rate, service_time, duration=5.0):
    latencies = []
    completed = 0
    start = time.time()

    while time.time() - start < duration:
        # simulate arrival
        time.sleep(1 / arrival_rate)

        req_start = time.time()
        time.sleep(service_time)  # simulate processing
        latency = time.time() - req_start

        latencies.append(latency)
        completed += 1

    throughput = completed / duration
    avg_latency = statistics.mean(latencies)

    return throughput, avg_latency


# Test different loads
service_time = 0.05  # 50 ms
loads = [5, 10, 15, 18]

print("Load(req/s)\tThroughput\tAvg Latency (s)")
for load in loads:
    thr, lat = simulate(load, service_time)
    print(f"{load}\t\t{thr:.2f}\t\t{lat:.4f}")
