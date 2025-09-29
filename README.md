# Xbox Controller -> ESP32 UDP Wheel Command Sender

Send left/right wheel velocity commands from an Xbox controller (Bluetooth paired on Windows) to your ESP32 robot firmware via UDP.

Matches the firmware's accepted packet formats:
1. Binary: 2 bytes (left,right) int8 each in range -127..127 (scaled -1..1)  
2. Binary + checksum: 3 bytes (left,right, xor)  
3. ASCII CSV: "<left>,<right>" floats with 3 decimals  

## Features
- Adjustable target IP / port
- Select packet format: CSV, compact binary, binary+checksum
- Deadzone control & rescaling outside deadzone
- Optional axis inversion (per side) & smoothing (exp filter)
- Rate limiting in Hz
- Event-based sending (only on change) or heartbeat zeros
- Clean exit on Ctrl+C

## Install (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run Examples
```powershell
# CSV at 30Hz
python -m controller_sender.cli --ip 192.168.1.50 --format csv

# Binary with checksum at 50Hz
python -m controller_sender.cli --ip 192.168.1.50 --format bin+chk --rate 50

# Only send when change >= 0.02 (no heartbeat)
python -m controller_sender.cli --ip 192.168.1.50 --format bin --change-threshold 0.02

# Invert left stick, custom deadzone
python -m controller_sender.cli --ip 192.168.1.50 --invert-left --deadzone 0.1
```

## Controller Axis Notes
The code tries axis index 4 for right Y (some mappings use 3). Adjust in `controller_sender/controller.py` if your mapping differs.

## Packet Scaling
Float -1.0..1.0 mapped to signed 8-bit -127..127 (avoids -128). Firmware divides by 127.0.

## TODO / Enhancements
- Add GUI status window
- Optional auto-discovery of ESP32 via mDNS
- Add watchdog heartbeat interval config

## License
MIT
