- [x] Clarify Project Requirements
  Summary: User wants a Python program on Windows that reads a paired (Bluetooth) Xbox controller and sends both stick Y axes (left/right wheels) over UDP to an ESP32 robot firmware. Supports ASCII CSV ("<left>,<right>") and compact binary (2 or 3 bytes with optional checksum). Needs deadzone, rate limiting, adjustable IP/port, optional axis inversion, optional smoothing, watchdog heartbeat (optional idle zeros), and CLI.

- [x] Scaffold the Project
  Created Python project with modules: controller input, packet formatting, UDP sender, CLI.

- [ ] Customize the Project
- [ ] Install Required Extensions
- [ ] Compile the Project
- [ ] Create and Run Task
- [ ] Launch the Project
- [ ] Ensure Documentation is Complete
