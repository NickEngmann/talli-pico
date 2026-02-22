# Attempt hardware imports; if not available (e.g., in host tests), set up mocks
try:
    import board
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
    IS_CIRCUITPYTHON = True
except ImportError:
    # Mock hardware modules for host testing
    class MockBoard:
        NEOPIXEL = None
    board = MockBoard()
    digitalio = type('MockDigitalIO', (), {})()
    seesaw = type('MockSeesaw', (), {})()
    rotaryio = type('MockRotaryIO', (), {})()
    rotary_neopixel = type('MockRotaryNeoPixel', (), {})()
    DIO = type('MockDIO', (), {})()
    adafruit_display_text = type('MockDisplayText', (), {'label': type('MockLabel', (), {})()})()
    bitmap_font = type('MockBitmapFont', (), {'load_font': lambda *a, **k: None})()
    framebufferio = type('MockFramebufferIO', (), {})()
    sharpdisplay = type('MockSharpDisplay', (), {})()
    time = __import__('time')
    displayio = type('MockDisplayIO', (), {})()
    alarm = type('MockAlarm', (), {})()
    microcontroller = type('MockMicrocontroller', (), {
        'nvm': bytearray(4),
        'temperature': 0.0,
        'voltage': 0.0,
        'unique_id': b'\x00' * 8
    })()
    neopixel = type('MockNeoPixel', (), {'NeoPixel': lambda *a, **k: type('MockPixel', (), {'fill': lambda s, c: None, 'show': lambda s: None, 'brightness': 1})()})()
    IS_CIRCUITPYTHON = False


# Load fonts once at startup to avoid memory leaks (only if on device)
try:
    FONT_SMALL = bitmap_font.load_font("/GothamBlack-54.bdf")
    FONT_LARGE = bitmap_font.load_font("/GothamBlack-48.bdf")
except (OSError, AttributeError):
    # OSError on device if font missing; AttributeError if bitmap_font is mocked (e.g., returns None)
    print("[ERROR] Failed to load font (or mocked)")
    FONT_SMALL = None
    FONT_LARGE = None


class BatchDisplayUpdate:
    def __init__(self, the_display):
        self.the_display = the_display
        self.auto_refresh = getattr(the_display, 'auto_refresh', True)

    def __enter__(self):
        if IS_CIRCUITPYTHON:
            self.the_display.auto_refresh = False

    def __exit__(self, unused1, unused2, unused3):
        if IS_CIRCUITPYTHON:
            self.the_display.refresh()
            self.the_display.auto_refresh = self.auto_refresh


# Global state variables (initialized later to avoid side effects at import)
locked = False
number = 0
last_displayed_number = 0
text_area = None
text_group = None
display = None
encoder_pixel = None
onboard_pixel = None


def save_state():
    if IS_CIRCUITPYTHON:
        if locked:
            print("[DEBUG]Locking in Memory...")
            microcontroller.nvm[3] = 1
        else:
            print("[DEBUG]Unlocking in Memory...")
            microcontroller.nvm[3] = 0


def load_state():
    if IS_CIRCUITPYTHON:
        return bool(microcontroller.nvm[3])
    else:
        return False  # Default for tests


def save_number(number):
    if IS_CIRCUITPYTHON:
        microcontroller.nvm[0:2] = number.to_bytes(2, 'little')


def load_number():
    if IS_CIRCUITPYTHON:
        try:
            number = int.from_bytes(microcontroller.nvm[0:2], 'little')
            print("[DEBUG]Number loaded from memory:", number)
            if number > 9999:
                number = 0
            return number
        except ValueError:
            return 0
    else:
        return 0  # Default for tests


def update_display():
    global last_displayed_number
    if IS_CIRCUITPYTHON:
        with BatchDisplayUpdate(display):
            if locked:
                text_area.text = ""
            else:
                if number < 1000:
                    text_area.text = f"{number:03}"
                    text_area.font = FONT_SMALL
                else:
                    text_area.text = f"{number:04}"
                    text_area.font = FONT_LARGE
                last_displayed_number = number
            display.root_group = text_group
            print("[DEBUG]Display updated. Number:", number, "Locked:", locked)


def blink_neopixels():
    if IS_CIRCUITPYTHON:
        # Initialize onboard WS2812 LED
        onboard_pixel = neopixel.NeoPixel(board.NEOPIXEL, 1)
        # Initialize rotary encoder NEOPIXEL
        encoder_pixel = rotary_neopixel.NeoPixel(seesaw, 6, 1)
        encoder_pixel.brightness = 1
        onboard_pixel.fill((0, 255, 0))
        encoder_pixel.fill((0, 255, 0))
        onboard_pixel.show()
        encoder_pixel.show()
        time.sleep(0.25)
        onboard_pixel.fill((0, 0, 0))
        encoder_pixel.fill((0, 0, 0))
        onboard_pixel.show()
        encoder_pixel.show()
    else:
        # Mock blink for tests
        print("[DEBUG]Blink neopixels (mocked)")