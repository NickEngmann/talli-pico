# talli-pico

CircuitPython firmware for a Pico-based digital counter with rotary encoder and OLED display.

## Overview

This project implements a digital counter device using a Raspberry Pi Pico microcontroller. The device features:

- **Rotary Encoder**: For intuitive input and navigation
- **OLED Display**: 128x64 SSD1306 display for showing counter values and status
- **Neopixel LED**: Visual feedback for user interactions
- **State Persistence**: Counter state is saved and restored on power cycle

## Hardware Requirements

### Components
- Raspberry Pi Pico (RP2040 microcontroller)
- 128x64 OLED Display (SSD1306 driver)
- Rotary Encoder Module
- Neopixel LED (WS2812)
- Push Button (for encoder interaction)

### Circuit Design
The hardware schematic is available in `hardware.fzz` (Fritzing format). See `imgs/hardware.png` for a visual reference.

## Installation

### Prerequisites
- Raspberry Pi Pico with CircuitPython firmware installed
- Adafruit CircuitPython libraries (included in `lib-backup/`)

### Setup Steps

1. **Download CircuitPython Firmware**: Visit [circuitpython.org](https://circuitpython.org/downloads) and download the latest UF2 file for Raspberry Pi Pico.

2. **Connect Pico**: Press and hold the BOOTSEL button on your Pico while connecting it to your computer via USB. Release the button once the RPI-RP2 drive appears.

3. **Install Firmware**: Drag and drop the CircuitPython UF2 file onto the RPI-RP2 drive. The drive will rename to CIRCUITPY.

4. **Copy Libraries**: Copy all files from the `lib-backup/` directory to the root of the CIRCUITPY drive.

5. **Copy Main Code**: Copy `code.py` to the root of the CIRCUITPY drive.

6. **Reset Pico**: Press the RESET button on your Pico to run the code.

## Usage

### Basic Operation
- **Rotate the encoder**: Change the counter value
- **Press the encoder button**: Confirm selection or toggle modes
- **LED Feedback**: The Neopixel LED provides visual feedback during interactions

### Features
- **Counter Display**: Shows current count value on the OLED display
- **State Persistence**: Automatically saves counter state to flash memory
- **Power Recovery**: Restores previous state on power cycle

## File Structure

```
talli-pico/
├── code.py                    # Main CircuitPython firmware
├── hardware.fzz               # Fritzing hardware schematic
├── imgs/
│   └── hardware.png          # Hardware diagram image
├── lib-backup/                # CircuitPython library files
│   ├── adafruit_displayio_ssd1306.mpy
│   ├── adafruit_bitmap_font/
│   ├── adafruit_seesaw/
│   └── ...
├── GothamBlack-36.bdf         # Font file (36pt)
├── GothamBlack-48.bdf         # Font file (48pt)
├── GothamBlack-54.bdf         # Font file (54pt)
├── README.md                  # This file
└── MARISOL.md                 # Pipeline context documentation
```

## Development

### Testing
This is embedded firmware that requires physical hardware or a CircuitPython simulator for testing. No pytest test suite exists.

### Dependencies
- CircuitPython libraries (included in lib-backup/)
- Adafruit CircuitPython libraries for RP2040
- GothamBlack font files for OLED display

### Building
This is a CircuitPython project - no traditional build process. Simply copy files to the CIRCUITPY drive.

## Known Issues

- Requires physical Raspberry Pi Pico hardware for deployment
- Font rendering depends on available GothamBlack .bdf files
- No automated test suite exists (embedded firmware project)

## Contributing

Contributions are welcome! Please ensure:
1. All tests pass before submitting changes
2. Hardware compatibility is maintained
3. Documentation is updated as needed

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## References

- [CircuitPython Documentation](https://docs.circuitpython.org/)
- [Adafruit CircuitPython Libraries](https://github.com/adafruit/Adafruit_CircuitPython)
- [Raspberry Pi Pico Datasheet](https://datasheets.raspberrypi.com/pico/raspberry-pi-pico-datasheet.pdf)

## Support

For issues or questions, please open an issue on the GitHub repository.
