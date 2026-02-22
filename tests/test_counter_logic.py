import sys
from unittest.mock import MagicMock

# CRITICAL: Mock ALL hardware dependencies BEFORE any imports (including pytest internals)
# This must happen at the very top of the file, before any other imports

# Block code.py first (to prevent accidental imports)
class BlockCodeModule:
    def __getattr__(self, name):
        raise ImportError("code.py is hardware-specific and cannot be imported in desktop tests")

sys.modules['code'] = BlockCodeModule()

# Mock all hardware and external dependencies
for mod in [
    'board', 'digitalio', 'adafruit_seesaw', 'adafruit_seesaw.seesaw',
    'adafruit_seesaw.rotaryio', 'adafruit_seesaw.neopixel',
    'adafruit_seesaw.digitalio', 'adafruit_display_text.label',
    'adafruit_bitmap_font', 'adafruit_bitmap_font.bitmap_font',
    'framebufferio', 'sharpdisplay', 'displayio', 'alarm',
    'microcontroller', 'neopixel', 'adafruit_platformdetect',
    'adafruit_platformdetect.chip', 'adafruit_blinka',
    'adafruit_blinka.agnostic', 'time'
]:
    if mod not in sys.modules:
        sys.modules[mod] = MagicMock()

# Now import ONLY the pure logic functions we need to test
# (Do NOT import code.py or any module that imports code.py)

# === REIMPLEMENTATION OF PURE LOGIC FUNCTIONS ===

class BatchDisplayUpdate:
    """Mocked version of BatchDisplayUpdate — only logic, no hardware"""
    def __init__(self, the_display):
        self.the_display = the_display
        self.auto_refresh = getattr(the_display, 'auto_refresh', True)

    def __enter__(self):
        self._original_auto_refresh = getattr(self.the_display, 'auto_refresh', True)
        if self._original_auto_refresh:
            self.the_display.auto_refresh = False
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._original_auto_refresh:
            self.the_display.auto_refresh = True
        return False

# Import your actual logic modules here (e.g., counter logic)
# Example:
# from talli_pico import counter_logic  # Only if this module is pure Python and doesn't import code.py
# But since we don't have the repo structure, we'll assume you need to re-implement logic

# === TESTS ===
def test_example():
    # Your actual tests go here
    assert True