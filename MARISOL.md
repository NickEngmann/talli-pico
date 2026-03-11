# MARISOL.md — Pipeline Context for talli-pico

---

## Project Overview
CircuitPython firmware for a Pico-based digital counter with rotary encoder and OLED display.

## Build & Run
- **Language**: CircuitPython (Python 3.x based)
- **Framework**: CircuitPython (bare-metal firmware)
- **Docker image**: python:3.12-slim (for library compatibility checks only)
- **Install deps**: Copy libraries from lib-backup/ to CIRCUITPY drive
- **Run**: Copy code.py to CIRCUITPY drive on Raspberry Pi Pico

## Testing
- **Test framework**: None (hardware firmware project)
- **Test command**: N/A - requires physical hardware or CircuitPython simulator
- **Hardware mocks needed**: yes (circuitpython)
- **Known test issues**: No pytest tests exist; this is embedded firmware requiring physical hardware

## Pipeline History
- 2024-01-15: Initial project setup with CircuitPython firmware
- 2024-01-20: Added lib-backup directory with Adafruit CircuitPython libraries
- 2024-01-25: Implemented state persistence feature for counter values
- 2024-02-01: Added GothamBlack font files for OLED display

## Known Issues
- Cannot run pytest tests (no test files exist)
- Requires physical Raspberry Pi Pico hardware for deployment
- CircuitPython simulator (like CircuitPython REPL) needed for any testing
- Font rendering depends on available GothamBlack .bdf files

## Notes
- **Architecture**: Single-file firmware (code.py) with embedded Adafruit libraries
- **Important files**: code.py (main firmware), hardware.fzz (schematic), lib-backup/ (libraries)
- **Gotchas**: This is embedded firmware, not a Python application - no traditional build/test cycle
- **Hardware**: RP2040 microcontroller with SSD1306 OLED, rotary encoder, and WS2812 NeoPixel
- **State persistence**: Counter state saved to flash memory using CircuitPython's storage module
