# stress_test.py
# This creates high CPU usage to test our auto-remediation

import multiprocessing
import time
import sys

def cpu_stress():
    """Keep CPU busy with calculations"""
    while True:
        # Do lots of math to keep CPU busy
        _ = [i**2 for i in range(10000)]

def main():
    print("=" * 50)
    print("🧪 CPU STRESS TEST")
    print("=" * 50)
    print("This will create high CPU usage to test auto-remediation")
    print("Press Ctrl+C to stop")
    print()
    
    # Get number of CPU cores
    cpu_count = multiprocessing.cpu_count()
    print(f"Starting {cpu_count} CPU-intensive processes...")
    
    # Start a process for each CPU core
    processes = []
    for i in range(cpu_count):
        p = multiprocessing.Process(target=cpu_stress)
        p.start()
        processes.append(p)
        print(f"  Process {i+1} started (PID: {p.pid})")
    
    print()
    print("💡 NOW RUN: python3 auto_remediation.py")
    print("   in another terminal to see auto-remediation in action!")
    
    try:
        # Keep running until user stops
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\nStopping stress test...")
        for p in processes:
            p.terminate()
        print("All stress processes stopped")

if __name__ == "__main__":
    main()