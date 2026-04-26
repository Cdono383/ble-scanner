# BLE Passive Scanner

A lightweight passive Bluetooth Low Energy (BLE) scanner for Linux. Captures and logs advertising packets from nearby BLE devices without connecting to or interacting with them.

## Overview

This tool passively monitors the 2.4GHz spectrum for BLE advertising packets, logging device MAC addresses, signal strength (RSSI), and device names to both the terminal and a CSV file. It is useful for RF reconnaissance, security research, and situational awareness of the wireless environment.

## Features

- Passive BLE device discovery
- Logs MAC address, RSSI, device name, and timestamp
- CSV output for analysis and post-processing
- Filters duplicate entries — only logs when a new device appears or signal shifts significantly
- Clean Ctrl+C handling
- No root required (see setup)

## Requirements

- Linux (tested on Kali Linux)
- Python 3.10+
- Bluetooth adapter
- BlueZ

## Installation

Install the required Python library:

```bash
pip install bleak --break-system-packages
```

Grant Python the necessary capabilities to access Bluetooth hardware without running as root:

```bash
sudo setcap 'cap_net_raw,cap_net_admin+eip' $(readlink -f $(which python3))
```

Ensure the Bluetooth service is running:

```bash
sudo systemctl start bluetooth
sudo bluetoothctl power on
```

## Usage

```bash
python src/ble_scanner.py
```

Output is printed to the terminal and logged to `ble_scan_results.csv` in the current directory.

### Example Output

```
[*] Logging to: /home/user/ble_scan_results.csv
[*] Starting BLE scan... (Ctrl+C to stop)

[09:17:41] 4E:BA:9A:65:24:98  RSSI:  -58dBm  Unknown
[09:17:41] 67:D4:36:53:88:DF  RSSI:  -45dBm  Unknown
[09:17:41] F6:1B:26:95:3C:8B  RSSI:  -88dBm  unit sleeping
[09:18:53] D9:00:33:3D:20:E3  RSSI:  -44dBm  Unknown
```

## Understanding the Output

**MAC Addresses**
- Addresses with locally administered bits set (e.g. `4E:`, `6B:`, `D9:`) are randomized — used by modern phones and laptops to prevent tracking
- Static OUI-based addresses identify specific hardware manufacturers

**RSSI**
- `-40 to -50 dBm` — very close, same room
- `-50 to -70 dBm` — nearby, within ~10 meters
- `-70 to -90 dBm` — through walls, ~20-30 meters
- `-90 to -100 dBm` — edge of range

**Device Names**
- Most modern devices do not broadcast names by default
- IoT devices, sensors, and audio hardware often broadcast identifiable names or telemetry strings

## Notes

- Requires BlueZ on Linux
- Bluetooth adapter must be powered on before running
- CSV file appends across sessions — delete or rename between runs if needed

## Part of a Larger Toolkit

This scanner is part of an ongoing RF and security research project. Related work includes ADS-B multi-sensor tracking, passive RF recon hardware, and embedded security tooling.

## License

MIT
