import pytest
from unittest.mock import MagicMock

# Global mocks for CircuitPython modules used across tests
@pytest.fixture(autouse=True)
def mock_circuitpython_modules():
    """Automatically mock all CircuitPython-specific modules for all tests."""
    modules_to_mock = {
        'board': MagicMock(),
        'digitalio': MagicMock(),
        'adafruit_seesaw': MagicMock(),
        'adafruit_display_text': MagicMock(),
        'adafruit_bitmap_font': MagicMock(),
        'framebufferio': MagicMock(),
        'sharpdisplay': MagicMock(),
        'time': MagicMock(),
        'displayio': MagicMock(),
        'neopixel': MagicMock(),
        'alarm': MagicMock(),
        'microcontroller': MagicMock(),
    }
    with patch.dict('sys.modules', modules_to_mock):
        yield