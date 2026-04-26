#!/usr/bin/env python3
"""
BLE Passive Scanner
Logs MAC addresses, RSSI, and device names to CSV and terminal.
Compatible with bleak 3.x
Usage: sudo python ble_scanner.py
"""

import asyncio
import csv
import os
import signal
import sys
from datetime import datetime
from bleak import BleakScanner

CSV_FILE = os.path.expanduser("~/ble_scan_results.csv")
FIELDNAMES = ["Timestamp", "MAC Address", "RSSI", "Device Name", "Raw Name"]

seen_devices = {}
running = True


def write_header():
    """Write CSV header if file doesn't exist or is empty."""
    file_exists = os.path.exists(CSV_FILE) and os.path.getsize(CSV_FILE) > 0
    if not file_exists:
        with open(CSV_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()
        print(f"[*] Logging to: {CSV_FILE}")


def log_device(address, rssi, name, raw_name):
    """Append device info to CSV."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writerow({
            "Timestamp": timestamp,
            "MAC Address": address,
            "RSSI": rssi,
            "Device Name": name,
            "Raw Name": raw_name or ""
        })


async def scan():
    global running

    print("[*] Starting BLE scan... (Ctrl+C to stop)\n")

    while running:
        try:
            devices = await BleakScanner.discover(timeout=5.0, return_adv=True)

            for address, (device, adv_data) in devices.items():
                rssi = adv_data.rssi if adv_data.rssi is not None else device.rssi
                local_name = adv_data.local_name or device.name
                display_name = local_name if local_name else "Unknown"

                prev = seen_devices.get(address)
                if prev is None or abs(prev - rssi) > 3:
                    seen_devices[address] = rssi
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    print(f"[{timestamp}] {address}  RSSI: {rssi:4}dBm  {display_name}")
                    log_device(address, rssi, display_name, local_name)

        except Exception as e:
            print(f"[!] Scan error: {e}")
            await asyncio.sleep(2)

        await asyncio.sleep(1)


def handle_interrupt(sig, frame):
    global running
    print("\n[*] Stopping scan...")
    running = False
    sys.exit(0)


if __name__ == "__main__":
    signal.signal(signal.SIGINT, handle_interrupt)
    write_header()
    try:
        asyncio.run(scan())
    except KeyboardInterrupt:
        print("\n[*] Scan stopped.")
        sys.exit(0)
