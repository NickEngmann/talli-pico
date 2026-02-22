import pytest
from unittest.mock import MagicMock, patch, Mock
import sys

# Create mock modules for CircuitPython dependencies
def create_mock_module(name):
    module = MagicMock()
    module.__name__ = name
    return module

# Mock all CircuitPython-specific modules before importing code
mock_modules = {
    'board': create_mock_module('board'),
    'digitalio': create_mock_module('digitalio'),
    'adafruit_seesaw': create_mock_module('adafruit_seesaw'),
    'adafruit_seesaw.seesaw': create_mock_module('adafruit_seesaw.seesaw'),
    'adafruit_seesaw.rotaryio': create_mock_module('adafruit_seesaw.rotaryio'),
    'adafruit_seesaw.neopixel': create_mock_module('adafruit_seesaw.neopixel'),
    'adafruit_seesaw.digitalio': create_mock_module('adafruit_seesaw.digitalio'),
    'adafruit_display_text.label': create_mock_module('adafruit_display_text.label'),
    'adafruit_bitmap_font': create_mock_module('adafruit_bitmap_font'),
    'framebufferio': create_mock_module('framebufferio'),
    'sharpdisplay': create_mock_module('sharpdisplay'),
    'time': create_mock_module('time'),
    'displayio': create_mock_module('displayio'),
    'alarm': create_mock_module('alarm'),
    'microcontroller': create_mock_module('microcontroller'),
    'neopixel': create_mock_module('neopixel'),
}

# Set up the mock modules in sys.modules
for name, module in mock_modules.items():
    sys.modules[name] = module

# Mock specific attributes
mock_modules['board'].NEOPIXEL = 'NEOPIXEL_PIN'

# Mock microcontroller.nvm as a bytearray
mock_nvm = bytearray(4)
mock_modules['microcontroller'].nvm = mock_nvm

# Mock time.sleep
mock_modules['time'].sleep = MagicMock()

# Mock bitmap_font.load_font
mock_font = MagicMock()
mock_font.get_glyph = MagicMock(return_value=None)
mock_modules['adafruit_bitmap_font'].bitmap_font.load_font = MagicMock(return_value=mock_font)

# Mock display objects
mock_display = MagicMock()
mock_display.auto_refresh = True
mock_display.refresh = MagicMock()

mock_text_area = MagicMock()
mock_text_area.text = ""
mock_text_area.font = None
mock_text_area.width = 100
mock_text_area.height = 20
mock_text_area.x = 0
mock_text_area.y = 0

# Mock text group
mock_text_group = MagicMock()
mock_text_group.append = MagicMock()
mock_text_group.pop = MagicMock()

# Mock encoder
mock_encoder = MagicMock()
mock_encoder.position = 0
mock_encoder.increment = MagicMock()
mock_encoder.decrement = MagicMock()

# Mock seesaw
mock_seesaw = MagicMock()
mock_seesaw.pin_mode = MagicMock()
mock_seesaw.digital_write = MagicMock()
mock_seesaw.digital_read = MagicMock()
mock_seesaw.encoder_position = MagicMock(return_value=0)
mock_seesaw.encoder_increment = MagicMock()

# Mock neopixel
mock_neopixel = MagicMock()
mock_neopixel.fill = MagicMock()
mock_neopixel.__setitem__ = MagicMock()
mock_neopixel.__getitem__ = MagicMock(return_value=(0, 0, 0))

# Mock buttons
mock_lock_button = MagicMock()
mock_lock_button.value = False
mock_lock_button.direction = MagicMock()
mock_lock_button.pull = MagicMock()

mock_encoder_button = MagicMock()
mock_encoder_button.value = False
mock_encoder_button.direction = MagicMock()
mock_encoder_button.pull = MagicMock()

# Store mocks for reuse in tests
pytest.mocks = {
    'display': mock_display,
    'text_area': mock_text_area,
    'text_group': mock_text_group,
    'encoder': mock_encoder,
    'seesaw': mock_seesaw,
    'neopixel': mock_neopixel,
    'lock_button': mock_lock_button,
    'encoder_button': mock_encoder_button,
}