import sys
from unittest.mock import MagicMock

# CRITICAL: Block code.py and hardware modules BEFORE pytest imports anything
# This must run at module import time, before any test collection
if 'code' not in sys.modules:
    class BlockCodeModule:
        def __getattr__(self, name):
            raise ImportError("code.py is hardware-specific and cannot be imported in desktop tests")
    sys.modules['code'] = BlockCodeModule()

# Also ensure board and related hardware libs are mocked early
for mod in [
    'board', 'digitalio', 'adafruit_seesaw', 'adafruit_seesaw.seesaw',
    'adafruit_seesaw.rotaryio', 'adafruit_seesaw.neopixel',
    'adafruit_seesaw.digitalio', 'adafruit_display_text.label',
    'adafruit_bitmap_font', 'adafruit_bitmap_font.bitmap_font',
    'framebufferio', 'sharpdisplay', 'displayio', 'alarm',
    'microcontroller', 'neopixel', 'adafruit_platformdetect',
    'adafruit_platformdetect.chip', 'adafruit_blinka',
    'adafruit_blinka.agnostic'
]:
    if mod not in sys.modules:
        sys.modules[mod] = MagicMock()

import pytest

@pytest.fixture(autouse=True)
def prevent_hardware_imports():
    """Ensure no hardware modules leak in during test execution"""
    # This is now mostly redundant due to early mocking, but kept for safety
    pass