import pytest
from unittest.mock import MagicMock
import sys

# Mock all hardware modules BEFORE any import (even indirectly)
sys.modules['board'] = MagicMock()
sys.modules['digitalio'] = MagicMock()
sys.modules['adafruit_seesaw'] = MagicMock()
sys.modules['adafruit_seesaw.seesaw'] = MagicMock()
sys.modules['adafruit_seesaw.rotaryio'] = MagicMock()
sys.modules['adafruit_seesaw.neopixel'] = MagicMock()
sys.modules['adafruit_seesaw.digitalio'] = MagicMock()
sys.modules['adafruit_display_text.label'] = MagicMock()
sys.modules['adafruit_bitmap_font'] = MagicMock()
sys.modules['adafruit_bitmap_font.bitmap_font'] = MagicMock()
sys.modules['framebufferio'] = MagicMock()
sys.modules['sharpdisplay'] = MagicMock()
sys.modules['time'] = MagicMock()
sys.modules['displayio'] = MagicMock()
sys.modules['alarm'] = MagicMock()
sys.modules['microcontroller'] = MagicMock()
sys.modules['neopixel'] = MagicMock()

# Now define the pure logic functions (extracted from code.py)
# === STATE PERSISTENCE LOGIC ===
def load_state_mock(nvm_data):
    """Simulates load_state() using provided NVM data (bytes-like list)"""
    return bool(nvm_data[3] if len(nvm_data) > 3 else 0)

def save_state_mock(nvm_data, locked):
    """Simulates save_state() — modifies nvm_data in-place"""
    nvm_data[3] = 1 if locked else 0

def save_number_mock(nvm_data, number):
    """Simulates save_number() — writes 2-byte little-endian to nvm_data[0:2]"""
    if not (0 <= number <= 65535):
        raise ValueError("Number out of range for 2-byte storage")
    nvm_data[0:2] = number.to_bytes(2, 'little')

def load_number_mock(nvm_data):
    """Simulates load_number() — reads 2-byte little-endian from nvm_data[0:2]"""
    try:
        number = int.from_bytes(nvm_data[0:2], 'little')
        if number > 9999:
            return 0
        return number
    except (ValueError, IndexError):
        return 0

# === NUMBER FORMATTING LOGIC ===
def format_number_for_display(number):
    """Pure logic: returns (text, font_path) based on number value"""
    if number < 1000:
        return (f"{number:03}", "/GothamBlack-54.bdf")
    else:
        return (f"{number:04}", "/GothamBlack-48.bdf")

# === DISPLAY UPDATE LOGIC (state-dependent formatting + batch update) ===
def compute_display_text_and_font(number, locked):
    """Pure logic: returns (text, font_path) — simulates update_display's formatting"""
    if locked:
        return ("", None)
    return format_number_for_display(number)

# === BATCH DISPLAY UPDATE MOCK ===
class BatchDisplayUpdateMock:
    def __init__(self, display_mock):
        self.display = display_mock
        self.auto_refresh_backup = display_mock.auto_refresh

    def __enter__(self):
        self.display.auto_refresh = False
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.display.refresh_called = True
        self.display.auto_refresh = self.auto_refresh_backup

# === TESTS ===

class TestStatePersistence:
    def test_load_state_returns_false_when_nvm_byte_3_is_zero(self):
        nvm = [0, 0, 0, 0]
        assert load_state_mock(nvm) is False

    def test_load_state_returns_true_when_nvm_byte_3_is_nonzero(self):
        nvm = [0, 0, 0, 1]
        assert load_state_mock(nvm) is True
        nvm = [0, 0, 0, 255]
        assert load_state_mock(nvm) is True

    def test_save_state_sets_byte_3_to_1_when_locked(self):
        nvm = [0, 0, 0, 0]
        save_state_mock(nvm, locked=True)
        assert nvm[3] == 1

    def test_save_state_sets_byte_3_to_0_when_unlocked(self):
        nvm = [0, 0, 0, 1]
        save_state_mock(nvm, locked=False)
        assert nvm[3] == 0

    def test_save_number_writes_two_bytes_little_endian(self):
        nvm = [0] * 4
        save_number_mock(nvm, 0x1234)
        assert nvm[0] == 0x34  # LSB
        assert nvm[1] == 0x12  # MSB

    def test_save_number_raises_error_for_number_over_65535(self):
        nvm = [0] * 4
        with pytest.raises(ValueError):
            save_number_mock(nvm, 65536)

    def test_load_number_returns_value_from_bytes(self):
        nvm = [0x34, 0x12, 0, 0]  # 0x1234 = 4660
        assert load_number_mock(nvm) == 4660

    def test_load_number_returns_zero_when_number_exceeds_9999(self):
        nvm = [0, 0x27, 0, 0]  # 0x2700 = 9984 → OK
        assert load_number_mock(nvm) == 9984
        nvm = [0, 0x28, 0, 0]  # 0x2800 = 10240 → reset to 0
        assert load_number_mock(nvm) == 0

    def test_load_number_returns_zero_on_invalid_bytes(self):
        nvm = [0xFF] * 4  # 0xFFFF = 65535 → >9999 → reset to 0
        assert load_number_mock(nvm) == 0

    def test_load_number_returns_zero_on_short_nvm(self):
        nvm = [0] * 1
        assert load_number_mock(nvm) == 0


class TestNumberFormatting:
    def test_format_number_under_1000_gives_3_digits(self):
        text, font = format_number_for_display(0)
        assert text == "000"
        assert font == "/GothamBlack-54.bdf"

    def test_format_number_999_gives_3_digits(self):
        text, font = format_number_for_display(999)
        assert text == "999"
        assert font == "/GothamBlack-54.bdf"

    def test_format_number_1000_gives_4_digits(self):
        text, font = format_number_for_display(1000)
        assert text == "1000"
        assert font == "/GothamBlack-48.bdf"

    def test_format_number_9999_gives_4_digits(self):
        text, font = format_number_for_display(9999)
        assert text == "9999"
        assert font == "/GothamBlack-48.bdf"


class TestDisplayUpdateLogic:
    def test_compute_display_text_when_locked_returns_empty(self):
        text, font = compute_display_text_and_font(123, locked=True)
        assert text == ""
        assert font is None

    def test_compute_display_text_when_unlocked_uses_format_number(self):
        text, font = compute_display_text_and_font(42, locked=False)
        assert text == "042"
        assert font == "/GothamBlack-54.bdf"

    def test_batch_display_update_mock_sets_auto_refresh_false_on_enter(self):
        display = MagicMock()
        display.auto_refresh = True
        with BatchDisplayUpdateMock(display) as batch:
            assert display.auto_refresh is False

    def test_batch_display_update_mock_calls_refresh_on_exit(self):
        display = MagicMock()
        display.auto_refresh = True
        with BatchDisplayUpdateMock(display):
            pass
        assert display.refresh_called is True

    def test_batch_display_update_mock_restores_auto_refresh_on_exit(self):
        display = MagicMock()
        display.auto_refresh = False
        with BatchDisplayUpdateMock(display):
            pass
        assert display.auto_refresh is False

    def test_batch_display_update_mock_restores_original_auto_refresh(self):
        display = MagicMock()
        display.auto_refresh = True
        with BatchDisplayUpdateMock(display):
            pass
        assert display.auto_refresh is True  # restored

    def test_batch_display_update_mock_preserves_original_value(self):
        display = MagicMock()
        display.auto_refresh = None
        with BatchDisplayUpdateMock(display):
            pass
        assert display.auto_refresh is None  # restored


# Optional: Integration test for full flow (state + formatting)
class TestEndToEndFlow:
    def test_full_state_and_display_flow(self):
        # Simulate: load number, compute display text, format
        nvm = [0x0E, 0x00, 0, 0]  # 14
        number = load_number_mock(nvm)
        assert number == 14

        text, font = compute_display_text_and_font(number, locked=False)
        assert text == "014"
        assert font == "/GothamBlack-54.bdf"

        # Save new number
        save_number_mock(nvm, 1234)
        assert nvm[0] == 0xD2  # 0x04D2 = 1234
        assert nvm[1] == 0x04

        # Verify loaded
        assert load_number_mock(nvm) == 1234

        # Check font switch
        text, font = compute_display_text_and_font(1234, locked=False)
        assert text == "1234"
        assert font == "/GothamBlack-48.bdf"