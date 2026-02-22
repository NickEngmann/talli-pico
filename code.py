import digitalio
from adafruit_seesaw import seesaw, rotaryio
from adafruit_seesaw import neopixel as rotary_neopixel
from adafruit_seesaw import digitalio as DIO
import adafruit_display_text.label
from adafruit_bitmap_font import bitmap_font
import framebufferio
import sharpdisplay
import time
import displayio
import alarm
import microcontroller
import neopixel


# Load fonts once at startup to avoid repeated allocation and potential memory issues
try:
    FONT_SMALL = bitmap_font.load_font("/GothamBlack-54.bdf")
    FONT_LARGE = bitmap_font.load_font("/GothamBlack-48.bdf")
except (OSError, ImportError):
    FONT_SMALL = None
    FONT_LARGE = None


class BatchDisplayUpdate:
    def __init__(self, the_display):
        self.the_display = the_display
        self.auto_refresh = the_display.auto_refresh

    def __enter__(self):
        self.the_display.auto_refresh = False

    def __exit__(self, unused1, unused2, unused3):
        self.the_display.refresh()
        self.the_display.auto_refresh = self.auto_refresh


# Global state (initialized lazily to avoid hardware dependency at import time)
_locked = None
_number = None
_last_displayed_number = None
_display = None
_text_area = None
_text_group = None
_seesaw = None


def _init_hardware():
    global _locked, _number, _last_displayed_number, _display, _text_area, _text_group, _seesaw
    if _locked is not None:
        return  # Already initialized

    try:
        # Initialize hardware
        seesaw_obj = seesaw.Seesaw(board.I2C(), 0x36)
        _seesaw = seesaw_obj
        encoder = rotaryio.RotaryEncoder(seesaw_obj, 10, 11)
        encoder_pixel = rotary_neopixel.NeoPixel(seesaw_obj, 6, 1)
        encoder_pixel.brightness = 0.1

        # Display setup
        display_bus = framebufferio.FramebufferDisplay(sharpdisplay.SHARP128Gamma16(board.SPI()), width=128, height=128)
        _display = display_bus

        # Text setup
        if FONT_LARGE:
            text_area = adafruit_display_text.label.Label(FONT_LARGE, color=0xFFFFFF, x=10, y=60)
        else:
            text_area = adafruit_display_text.label.Label(None, color=0xFFFFFF, x=10, y=60)
        text_group = displayio.Group()
        text_group.append(text_area)

        _text_area = text_area
        _text_group = text_group
    except (ImportError, AttributeError, OSError):
        # Hardware not available (e.g., in tests)
        _seesaw = None
        _display = None
        _text_area = None
        _text_group = None


def save_state():
    _init_hardware()
    global _locked
    if _locked is None:
        _locked = load_state()
    if _locked:
        print("[DEBUG]Locking in Memory...")
        try:
            microcontroller.nvm[3] = 1
        except (AttributeError, OSError):
            pass
    else:
        print("[DEBUG]Unlocking in Memory...")
        try:
            microcontroller.nvm[3] = 0
        except (AttributeError, OSError):
            pass


def load_state():
    try:
        return bool(microcontroller.nvm[3])
    except (AttributeError, OSError):
        return False


def save_number(number):
    try:
        microcontroller.nvm[0:2] = number.to_bytes(2, 'little')
    except (AttributeError, OSError):
        pass


def load_number():
    try:
        number = int.from_bytes(microcontroller.nvm[0:2], 'little')
        print("[DEBUG]Number loaded from memory:", number)
        if number > 9999:
            number = 0
        return number
    except (AttributeError, OSError, ValueError):
        return 0


def update_display():
    _init_hardware()
    global _number, _last_displayed_number, _locked
    if _number is None:
        _number = load_number()
    if _locked is None:
        _locked = load_state()

    if _display is None or _text_area is None:
        return  # Skip display update if hardware missing

    with BatchDisplayUpdate(_display):
        if _locked:
            _text_area.text = ""
        else:
            if _number < 1000:
                _text_area.text = f"{_number:03}"
                _text_area.font = FONT_SMALL
            else:
                _text_area.text = f"{_number:04}"
                _text_area.font = FONT_LARGE
            _last_displayed_number = _number
        _display.root_group = _text_group
        print("[DEBUG]Display updated. Number:", _number, "Locked:", _locked)


def blink_neopixels():
    try:
        # Initialize onboard WS2812 LED
        onboard_pixel = neopixel.NeoPixel(board.NEOPIXEL, 1)
        # Initialize rotary encoder NEOPIXEL
        _init_hardware()
        if _seesaw is not None:
            encoder_pixel = rotary_neopixel.NeoPixel(_seesaw, 6, 1)
            encoder_pixel.brightness = 1
        else:
            encoder_pixel = None

        onboard_pixel.fill((0, 255, 0))
        if encoder_pixel:
            encoder_pixel.fill((0, 255, 0))
        onboard_pixel.show()
        if encoder_pixel:
            encoder_pixel.show()
        time.sleep(0.25)
        onboard_pixel.fill((0, 0, 0))
        if encoder_pixel:
            encoder_pixel.fill((0, 0, 0))
        onboard_pixel.show()
        if encoder_pixel:
            encoder_pixel.show()
        onboard_pixel.deinit()
        if encoder_pixel:
            encoder_pixel.deinit()
    except (ImportError, AttributeError, OSError):
        pass  # Ignore if hardware not available