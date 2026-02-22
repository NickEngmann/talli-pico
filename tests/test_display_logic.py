import pytest
from unittest.mock import MagicMock, call, patch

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
    }
    with patch.dict('sys.modules', modules_to_mock):
        yield

class MockGroup:
    def __init__(self):
        self.elements = []

    def append(self, item):
        self.elements.append(item)

    def pop(self, index=-1):
        return self.elements.pop(index)

class MockLabel:
    def __init__(self, font=None, text="", x=0, y=0, color=0xFFFFFF):
        self.font = font
        self.text = text
        self.x = x
        self.y = y
        self.color = color

@pytest.fixture
def mock_display():
    display = MagicMock()
    display.width = 128
    display.height = 64
    return display

@pytest.fixture
def mock_font():
    return MagicMock()

@pytest.fixture
def display_manager(mock_display, mock_font):
    with patch('adafruit_display_text.label.Label', MockLabel):
        from display_logic import DisplayManager
        return DisplayManager(mock_display, mock_font)

class TestDisplayManager:
    def test_initializes_display_group(self, display_manager):
        assert display_manager.group is not None
        assert len(display_manager.group.elements) == 2  # Title + number label

    def test_update_display_updates_label_text(self, display_manager, mock_font):
        # Initial state
        number_label = display_manager.group.elements[1]
        assert number_label.text == "000"

        # Update
        display_manager.update(42)
        assert number_label.text == "042"

    def test_update_display_preserves_position_and_color(self, display_manager):
        number_label = display_manager.group.elements[1]
        original_x = number_label.x
        original_y = number_label.y
        original_color = number_label.color
        
        display_manager.update(42)
        
        assert number_label.x == original_x
        assert number_label.y == original_y
        assert number_label.color == original_color

    def test_update_display_with_large_number(self, display_manager):
        display_manager.update(1234)
        number_label = display_manager.group.elements[1]
        assert number_label.text == "1,234"