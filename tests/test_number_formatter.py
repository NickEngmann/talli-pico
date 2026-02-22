import pytest
from unittest.mock import MagicMock, patch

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

class TestNumberFormatter:
    def test_format_zero(self):
        from number_formatter import format_tally
        assert format_tally(0) == "000"

    def test_format_single_digit(self):
        from number_formatter import format_tally
        assert format_tally(7) == "007"

    def test_format_two_digits(self):
        from number_formatter import format_tally
        assert format_tally(42) == "042"

    def test_format_three_digits(self):
        from number_formatter import format_tally
        assert format_tally(123) == "123"

    def test_format_four_digits(self):
        from number_formatter import format_tally
        assert format_tally(1000) == "1,000"

    def test_format_large_number_with_commas(self):
        from number_formatter import format_tally
        assert format_tally(1234567) == "1,234,567"

    def test_negative_numbers_not_allowed(self):
        from number_formatter import format_tally
        # Should clamp to 0 (as per typical tally counter behavior)
        assert format_tally(-5) == "000"