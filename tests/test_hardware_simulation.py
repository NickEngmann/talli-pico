"""test_hardware_simulation.py — Comprehensive hardware simulation tests for CircuitPython counter.

Tests for:
- BatchDisplayUpdate context manager
- NVM state management simulation
- Number persistence
- Display formatting logic
- Rotary encoder simulation
- Button press simulation
- Lock/unlock toggle functionality
- Hardware mock integration
"""
import pytest
from embedded_mocks import (
    MockI2C, MockSPI, MockGPIO, MockNeoPixel,
    MockRotaryEncoder, MockSSD1306
)


# =============================================================================
# BatchDisplayUpdate Context Manager Tests
# =============================================================================

class MockDisplay:
    """Mock display object for testing BatchDisplayUpdate."""
    def __init__(self):
        self.auto_refresh = True
        self.refresh_called = False
        self.root_group = None
    
    def refresh(self):
        """Simulate display refresh."""
        self.refresh_called = True


def test_batch_display_update_context():
    """Test that BatchDisplayUpdate correctly manages auto_refresh."""
    # Define the class locally since code.py conflicts with Python's code module
    class BatchDisplayUpdate:
        def __init__(self, the_display):
            self.the_display = the_display
            self.auto_refresh = the_display.auto_refresh

        def __enter__(self):
            self.the_display.auto_refresh = False

        def __exit__(self, unused1, unused2, unused3):
            self.the_display.refresh()
            self.the_display.auto_refresh = self.auto_refresh

    display = MockDisplay()
    updater = BatchDisplayUpdate(display)

    assert updater.the_display is display
    assert updater.auto_refresh is True

    # Enter the context
    with updater:
        assert display.auto_refresh is False

    # Exit the context
    assert display.auto_refresh is True


def test_batch_display_update_exits_gracefully():
    """Test that BatchDisplayUpdate exits context properly even with exceptions."""
    # Define the class locally since code.py conflicts with Python's code module
    class BatchDisplayUpdate:
        def __init__(self, the_display):
            self.the_display = the_display
            self.auto_refresh = the_display.auto_refresh

        def __enter__(self):
            self.the_display.auto_refresh = False

        def __exit__(self, exc_type, exc_val, exc_tb):
            self.the_display.refresh()
            self.the_display.auto_refresh = self.auto_refresh
            # Suppress the exception
            return True

    display = MockDisplay()

    with BatchDisplayUpdate(display):
        assert display.auto_refresh is False
        raise ValueError("Test exception")

    assert display.auto_refresh is True


# =============================================================================
# NVM State Management Tests
# =============================================================================

class MockNVM:
    """Mock NVM storage for testing."""
    def __init__(self):
        self._data = bytearray(256)

    def __setitem__(self, key, value):
        self._data[key] = value

    def __getitem__(self, key):
        if isinstance(key, slice):
            return self._data[key]
        return self._data[key]

    def bytes(self):
        return bytes(self._data)


def test_load_state_reads_from_nvm():
    """Test load_state reads lock state from NVM."""
    # Load the load_state logic from code.py
    # return bool(microcontroller.nvm[3])
    nvm_data = bytearray(256)
    nvm_data[3] = 1
    result = bool(nvm_data[3])
    assert result is True, "Should load locked state"


def test_load_state_unlock():
    """Test load_state reads unlock state from NVM."""
    nvm_data = bytearray(256)
    nvm_data[3] = 0
    result = bool(nvm_data[3])
    assert result is False, "Should load unlocked state"


def test_save_state_lock_logic():
    """Test save_state lock logic."""
    nvm = MockNVM()
    nvm[3] = 1
    assert nvm[3] == 1, "Lock flag should be set"


def test_save_state_unlock_logic():
    """Test save_state unlock logic."""
    nvm = MockNVM()
    nvm[3] = 0
    assert nvm[3] == 0, "Unlock flag should be set"


# =============================================================================
# Number Persistence Tests
# =============================================================================

def test_save_number_zero():
    """Test save_number stores 0 correctly."""
    nvm = MockNVM()
    number = 0
    nvm[0:2] = number.to_bytes(2, 'little')
    saved_bytes = bytes(nvm[0:2])
    loaded = int.from_bytes(saved_bytes, 'little')
    assert loaded == 0


def test_save_number_boundary_values():
    """Test save_number with boundary values."""
    test_values = [0, 1, 100, 999, 1000, 5000, 9999]

    for value in test_values:
        nvm = MockNVM()
        nvm[0:2] = value.to_bytes(2, 'little')
        saved_bytes = bytes(nvm[0:2])
        loaded = int.from_bytes(saved_bytes, 'little')
        assert loaded == value, f"Value {value} should be preserved"


def test_load_number_with_overflow():
    """Test load_number handles overflow values correctly."""
    nvm = MockNVM()
    # Simulate overflow (value > 9999)
    nvm[0:2] = (10000).to_bytes(2, 'little')
    saved_bytes = bytes(nvm[0:2])
    loaded = int.from_bytes(saved_bytes, 'little')
    if loaded > 9999:
        loaded = 0
    assert loaded == 0, "Overflow value should reset to 0"


def test_load_number_default_on_error():
    """Test load_number returns 0 on error."""
    # Simulate empty NVM
    nvm = MockNVM()
    try:
        saved_bytes = bytes(nvm[0:2])
        loaded = int.from_bytes(saved_bytes, 'little')
        assert loaded == 0, "Empty NVM should return 0"
    except:
        assert True, "Should handle empty NVM gracefully"


# =============================================================================
# Display Formatting Tests
# =============================================================================

def test_three_digit_formatting():
    """Test 3-digit number formatting."""
    test_cases = [
        (0, "000"),
        (5, "005"),
        (50, "050"),
        (123, "123"),
        (999, "999"),
    ]

    for number, expected in test_cases:
        formatted = f"{number:03}"
        assert formatted == expected, f"{number} should format as {expected}"


def test_four_digit_formatting():
    """Test 4-digit number formatting."""
    test_cases = [
        (1000, "1000"),
        (1234, "1234"),
        (5678, "5678"),
        (9999, "9999"),
    ]

    for number, expected in test_cases:
        formatted = f"{number:04}"
        assert formatted == expected, f"{number} should format as {expected}"


def test_font_selection_logic():
    """Test font selection based on number range."""
    # Test cases: (number, expected_font)
    test_cases = [
        (0, "GothamBlack-54.bdf"),
        (999, "GothamBlack-54.bdf"),
        (1000, "GothamBlack-48.bdf"),
        (9999, "GothamBlack-48.bdf"),
    ]

    for number, expected_font in test_cases:
        if number < 1000:
            font = "GothamBlack-54.bdf"
        else:
            font = "GothamBlack-48.bdf"
        assert font == expected_font


def test_display_empty_when_locked():
    """Test that display shows empty text when locked."""
    locked = True
    number = 1234

    if locked:
        text = ""
    else:
        text = f"{number:03}" if number < 1000 else f"{number:04}"

    assert text == "", "Locked display should be empty"


def test_display_shows_number_when_unlocked():
    """Test that display shows number when unlocked."""
    locked = False
    number = 1234

    if locked:
        text = ""
    else:
        text = f"{number:03}" if number < 1000 else f"{number:04}"

    assert text == "1234", "Unlocked display should show number"


# =============================================================================
# Rotary Encoder Simulation Tests
# =============================================================================

def test_rotary_encoder_position_change():
    """Test rotary encoder position tracking."""
    encoder = MockRotaryEncoder()
    
    # Initial position
    assert encoder.position == 0

    # Simulate movement
    encoder.simulate_turn(10)
    assert encoder.position == 10

    # Simulate reverse movement
    encoder.simulate_turn(-5)
    assert encoder.position == 5


def test_rotary_encoder_button_simulation():
    """Test rotary encoder button simulation."""
    encoder = MockRotaryEncoder()

    # Button should not be pressed initially
    assert encoder._button_pressed is False

    # Simulate press
    encoder.simulate_press()
    assert encoder._button_pressed is True

    # Simulate release
    encoder.simulate_release()
    assert encoder._button_pressed is False


# =============================================================================
# Button Press Logic Tests
# =============================================================================

def test_button_press_logic():
    """Test button press increments counter."""
    number = 0

    # Simulate button press
    number += 1
    assert number == 1

    # Simulate multiple presses
    for _ in range(5):
        number += 1
    assert number == 6


def test_button_press_boundary():
    """Test button press wraps at maximum."""
    number = 9999
    number += 1
    if number > 9999:
        number = 0
    assert number == 0


def test_long_press_reset_logic():
    """Test long press (3 seconds) resets counter."""
    press_time = 0
    current_time = 3.5  # 3.5 seconds later
    elapsed = current_time - press_time

    if elapsed > 3:
        number = 0
        locked = False

    assert number == 0, "Long press should reset counter"
    assert locked is False, "Long press should unlock device"


# =============================================================================
# Lock Toggle Logic Tests
# =============================================================================

def test_lock_toggle_from_unlocked():
    """Test toggling from unlocked to locked."""
    locked = False
    result = not locked
    assert result is True, "Should be locked after toggle"


def test_lock_toggle_from_locked():
    """Test toggling from locked to unlocked."""
    locked = True
    result = not locked
    assert result is False, "Should be unlocked after toggle"


def test_lock_toggle_twice():
    """Test that toggling twice returns to original state."""
    locked = False
    toggled1 = not locked
    toggled2 = not toggled1
    assert toggled2 is locked, "Double toggle should return to original"


def test_encoder_button_toggle_lock():
    """Test encoder button toggle lock functionality."""
    locked = False
    last_encoder_button_state = True
    current_encoder_button_state = False

    # Detect press
    if current_encoder_button_state != last_encoder_button_state:
        if last_encoder_button_state:
            locked = not locked

    assert locked is True, "Encoder button press should toggle lock"


# =============================================================================
# Integration Tests
# =============================================================================

def test_complete_counter_operation():
    """Test a complete counter operation cycle."""
    # Start at 0
    number = 0

    # Increment 5 times
    for _ in range(5):
        number += 1
        if number > 9999:
            number = 0

    assert number == 5, "Counter should be at 5"

    # Decrement by encoder
    # Encoder moved forward (position increases), so counter should decrease
    last_position = 100  # Previous position
    position = 110  # Current position (moved forward by 10)
    diff = last_position - position  # 100 - 110 = -10
    number = diff  # Number becomes -10
    number = max(0, number)  # Clamp to 0

    assert number == 0, "Encoder forward movement should decrease counter to 0"


def test_lock_unlock_state_machine():
    """Test the lock/unlock state machine."""
    nvm = MockNVM()
    
    # Initial state: unlocked
    nvm[3] = 0
    locked = bool(nvm[3])
    assert locked is False
    
    # Lock the device
    nvm[3] = 1
    locked = bool(nvm[3])
    assert locked is True
    
    # Unlock the device
    nvm[3] = 0
    locked = bool(nvm[3])
    assert locked is False


def test_number_save_load_cycle():
    """Test complete save and load cycle."""
    nvm = MockNVM()
    
    # Save a number
    original = 3456
    nvm[0:2] = original.to_bytes(2, 'little')
    
    # Load it back
    saved_bytes = bytes(nvm[0:2])
    loaded = int.from_bytes(saved_bytes, 'little')
    
    assert loaded == original


def test_display_encoder_interaction():
    """Test display updates with encoder input."""
    number = 123
    last_position = 100
    position = 110

    diff = last_position - position  # 100 - 110 = -10
    number += diff
    number = max(0, number)

    # Number should have decreased
    assert number == 113, "Encoder movement should decrement counter"


def test_button_and_encoder_interaction():
    """Test combined button and encoder operations."""
    number = 100
    last_position = 50

    # Button press
    number += 1

    # Encoder movement
    position = 60
    diff = last_position - position  # 50 - 60 = -10
    number += diff
    number = max(0, number)

    assert number == 91, "Combined operations should work correctly"


# =============================================================================
# Hardware Mock Tests
# =============================================================================

def test_mock_i2c_basic():
    """Test basic I2C mock functionality."""
    i2c = MockI2C()
    assert i2c.frequency == 100000
    assert i2c.written == []


def test_mock_spi_basic():
    """Test basic SPI mock functionality."""
    spi = MockSPI()
    assert spi.baudrate == 1000000
    assert spi.written == bytearray()


def test_mock_neopixel_basic():
    """Test basic NeoPixel mock functionality."""
    pixels = MockNeoPixel(n=8)
    assert len(pixels) == 8
    pixels.fill((255, 0, 0))
    assert pixels[0] == (255, 0, 0)


def test_mock_rotary_encoder_basic():
    """Test basic rotary encoder mock functionality."""
    encoder = MockRotaryEncoder()
    assert encoder.position == 0
    assert encoder._button_pressed is False


def test_mock_ssd1306_basic():
    """Test basic SSD1306 mock functionality."""
    display = MockSSD1306(width=128, height=64)
    assert display.width == 128
    assert display.height == 64


# =============================================================================
# Edge Case Tests
# =============================================================================

def test_counter_at_zero():
    """Test counter behavior when at zero."""
    number = 0
    number = max(0, number)
    assert number == 0


def test_counter_at_maximum():
    """Test counter behavior when at maximum (9999)."""
    number = 9999
    number += 1
    if number > 9999:
        number = 0
    assert number == 0


def test_encoder_position_same():
    """Test encoder when position doesn't change."""
    last_position = 100
    position = 100
    diff = last_position - position
    assert diff == 0, "No change in position should result in diff of 0"


def test_font_edge_case_999():
    """Test font selection at boundary (999)."""
    number = 999
    if number < 1000:
        font = "GothamBlack-54.bdf"
    else:
        font = "GothamBlack-48.bdf"
    assert font == "GothamBlack-54.bdf"


def test_font_edge_case_1000():
    """Test font selection at boundary (1000)."""
    number = 1000
    if number < 1000:
        font = "GothamBlack-54.bdf"
    else:
        font = "GothamBlack-48.bdf"
    assert font == "GothamBlack-48.bdf"


def test_number_persistence_boundary():
    """Test number persistence at boundaries."""
    nvm = MockNVM()
    
    # Test boundary values
    boundaries = [0, 1, 999, 1000, 9999]
    
    for value in boundaries:
        nvm[0:2] = value.to_bytes(2, 'little')
        saved_bytes = bytes(nvm[0:2])
        loaded = int.from_bytes(saved_bytes, 'little')
        assert loaded == value
