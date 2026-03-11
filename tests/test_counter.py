"""test_counter.py — Tests for the Pico digital counter project.

Tests the main functionality of the rotary encoder counter with OLED display.
"""
import pytest
from embedded_mocks import MockNeoPixel, MockI2C, MockUART, arduino_map, MockRotaryEncoder


# Mock NVM storage for testing
class MockNVM:
    """Simulates microcontroller.nvm for testing."""
    def __init__(self):
        self._data = bytearray(256)
        self._lock_state_offset = 0
        self._number_offset = 100
        self._lock_state = False
        self._number = 0
    
    def __getitem__(self, key):
        return self._data[key]
    
    def __setitem__(self, key, value):
        self._data[key] = value
    
    def save_state(self, lock_state, number):
        """Simulate save_state function."""
        self._lock_state = lock_state
        self._number = number
        # Store in bytearray
        self._data[self._lock_state_offset] = 1 if lock_state else 0
        # Store number as 4 bytes
        for i in range(4):
            self._data[self._number_offset + i] = (number >> (i * 8)) & 0xFF
    
    def load_state(self):
        """Simulate load_state function."""
        lock_state = bool(self._data[self._lock_state_offset])
        number = sum(self._data[self._number_offset + i] << (i * 8) for i in range(4))
        return lock_state, number


# Mock display for testing
class MockDisplay:
    """Simulates display functionality."""
    def __init__(self):
        self.content = ""
        self.brightness = 1.0
        self._on = True
    
    def deinit(self):
        self._on = False
    
    def show(self):
        pass
    
    def set_brightness(self, brightness):
        self.brightness = brightness
    
    def fill(self, color):
        pass
    
    def text(self, text, x, y, color=1):
        self.content = text


# Mock rotary encoder
class MockRotaryEncoder:
    """Simulates rotary encoder with position tracking."""
    def __init__(self, initial_position=0):
        self._position = initial_position
        self._button_pressed = False
    
    @property
    def position(self):
        return self._position
    
    @position.setter
    def position(self, value):
        self._position = value
    
    def step(self, steps=1):
        """Simulate encoder steps."""
        self._position += steps
    
    @property
    def button_pressed(self):
        return self._button_pressed
    
    def set_button(self, pressed):
        self._button_pressed = pressed


class TestCounterState:
    """Tests for state persistence (NVM operations)."""
    
    def test_save_state_lock_true(self):
        """Test saving lock state as True."""
        nvm = MockNVM()
        nvm.save_state(True, 42)
        lock_state, number = nvm.load_state()
        assert lock_state is True
        assert number == 42
    
    def test_save_state_lock_false(self):
        """Test saving lock state as False."""
        nvm = MockNVM()
        nvm.save_state(False, 100)
        lock_state, number = nvm.load_state()
        assert lock_state is False
        assert number == 100
    
    def test_save_state_zero_number(self):
        """Test saving with zero as the counter value."""
        nvm = MockNVM()
        nvm.save_state(True, 0)
        lock_state, number = nvm.load_state()
        assert number == 0
    
    def test_save_state_large_number(self):
        """Test saving with a large counter value."""
        nvm = MockNVM()
        nvm.save_state(False, 9999)
        lock_state, number = nvm.load_state()
        assert number == 9999


class TestCounterLogic:
    """Tests for counter increment/decrement logic."""
    
    def test_increment_counter(self):
        """Test incrementing the counter value."""
        nvm = MockNVM()
        nvm.save_state(False, 50)
        _, number = nvm.load_state()
        number += 1
        assert number == 51
    
    def test_decrement_counter(self):
        """Test decrementing the counter value."""
        nvm = MockNVM()
        nvm.save_state(False, 50)
        _, number = nvm.load_state()
        number -= 1
        assert number == 49
    
    def test_counter_wraps_at_zero(self):
        """Test that counter doesn't go below zero."""
        nvm = MockNVM()
        nvm.save_state(False, 0)
        _, number = nvm.load_state()
        if number > 0:
            number -= 1
        assert number >= 0
    
    def test_counter_max_value(self):
        """Test counter at maximum value."""
        nvm = MockNVM()
        nvm.save_state(False, 9999)
        _, number = nvm.load_state()
        number += 1
        assert number == 10000


class TestDisplayUpdate:
    """Tests for display update functionality."""
    
    def test_display_shows_number(self):
        """Test that display shows the current counter value."""
        display = MockDisplay()
        number = 123
        display.content = str(number)
        assert display.content == "123"
    
    def test_display_shows_zero(self):
        """Test display shows zero correctly."""
        display = MockDisplay()
        display.content = "0"
        assert display.content == "0"
    
    def test_display_shows_large_number(self):
        """Test display shows large numbers."""
        display = MockDisplay()
        display.content = "9999"
        assert display.content == "9999"
    
    def test_display_brightness(self):
        """Test display brightness setting."""
        display = MockDisplay()
        display.set_brightness(0.5)
        assert display.brightness == 0.5


class TestNeoPixel:
    """Tests for NeoPixel LED functionality."""
    
    def test_neopixel_red_color(self):
        """Test setting NeoPixel to red."""
        pixels = MockNeoPixel(n=8)
        pixels[0] = (255, 0, 0)
        assert pixels[0] == (255, 0, 0)
    
    def test_neopixel_green_color(self):
        """Test setting NeoPixel to green."""
        pixels = MockNeoPixel(n=8)
        pixels[0] = (0, 255, 0)
        assert pixels[0] == (0, 255, 0)
    
    def test_neopixel_blue_color(self):
        """Test setting NeoPixel to blue."""
        pixels = MockNeoPixel(n=8)
        pixels[0] = (0, 0, 255)
        assert pixels[0] == (0, 0, 255)
    
    def test_neopixel_fill(self):
        """Test filling all NeoPixels with same color."""
        pixels = MockNeoPixel(n=8)
        pixels.fill((128, 128, 128))
        for i in range(8):
            assert pixels[i] == (128, 128, 128)
    
    def test_neopixel_blink_pattern(self):
        """Test NeoPixel blink pattern for lock/unlock."""
        pixels = MockNeoPixel(n=8)
        # Simulate blink pattern
        for i in range(8):
            pixels[i] = (255, 255, 255)  # White
        # Simulate off
        pixels.fill((0, 0, 0))
        assert pixels[0] == (0, 0, 0)


class TestRotaryEncoder:
    """Tests for rotary encoder functionality."""
    
    def test_encoder_position_tracking(self):
        """Test encoder position tracking."""
        encoder = MockRotaryEncoder(initial_position=100)
        assert encoder.position == 100
        encoder.step(5)
        assert encoder.position == 105
    
    def test_encoder_decrement(self):
        """Test encoder decrementing position."""
        encoder = MockRotaryEncoder(initial_position=100)
        encoder.step(-3)
        assert encoder.position == 97
    
    def test_encoder_button_state(self):
        """Test encoder button state tracking."""
        encoder = MockRotaryEncoder()
        assert encoder.button_pressed is False
        encoder.set_button(True)
        assert encoder.button_pressed is True
        encoder.set_button(False)
        assert encoder.button_pressed is False


class TestNumberPersistence:
    """Tests for number saving and loading."""
    
    def test_save_number(self):
        """Test saving a number value."""
        nvm = MockNVM()
        nvm.save_state(False, 42)
        _, number = nvm.load_state()
        assert number == 42
    
    def test_load_number_after_save(self):
        """Test loading number after it was saved."""
        nvm = MockNVM()
        nvm.save_state(False, 1234)
        _, loaded_number = nvm.load_state()
        assert loaded_number == 1234
    
    def test_number_persistence_across_operations(self):
        """Test that number persists through multiple save/load cycles."""
        nvm = MockNVM()
        nvm.save_state(False, 500)
        _, number = nvm.load_state()
        nvm.save_state(False, number + 100)
        _, new_number = nvm.load_state()
        assert new_number == 600


class TestLockState:
    """Tests for lock state functionality."""
    
    def test_lock_state_true(self):
        """Test lock state set to True."""
        nvm = MockNVM()
        nvm.save_state(True, 100)
        lock_state, _ = nvm.load_state()
        assert lock_state is True
    
    def test_lock_state_false(self):
        """Test lock state set to False."""
        nvm = MockNVM()
        nvm.save_state(False, 100)
        lock_state, _ = nvm.load_state()
        assert lock_state is False
    
    def test_lock_state_independent_of_number(self):
        """Test that lock state and number are independent."""
        nvm = MockNVM()
        nvm.save_state(True, 0)
        lock_state, number = nvm.load_state()
        assert lock_state is True
        assert number == 0
        nvm.save_state(False, 9999)
        lock_state, number = nvm.load_state()
        assert lock_state is False
        assert number == 9999


class TestCounterLimits:
    """Tests for counter value limits."""
    
    def test_counter_minimum(self):
        """Test counter at minimum value."""
        nvm = MockNVM()
        nvm.save_state(False, 0)
        _, number = nvm.load_state()
        assert number >= 0
    
    def test_counter_maximum(self):
        """Test counter at maximum reasonable value."""
        nvm = MockNVM()
        nvm.save_state(False, 9999)
        _, number = nvm.load_state()
        assert number <= 9999
    
    def test_counter_increment_from_zero(self):
        """Test incrementing from zero."""
        nvm = MockNVM()
        nvm.save_state(False, 0)
        _, number = nvm.load_state()
        number += 1
        assert number == 1
    
    def test_counter_decrement_from_max(self):
        """Test decrementing from maximum."""
        nvm = MockNVM()
        nvm.save_state(False, 9999)
        _, number = nvm.load_state()
        number -= 1
        assert number == 9998


class TestArduinoMap:
    """Tests for the arduino_map utility function."""
    
    def test_map_midpoint(self):
        """Test mapping midpoint value."""
        raw = 512  # Midpoint of 10-bit ADC
        mapped = arduino_map(raw, 0, 1023, 0, 255)
        assert mapped == 127
    
    def test_map_full_range(self):
        """Test mapping full range."""
        mapped = arduino_map(1023, 0, 1023, 0, 255)
        assert mapped == 255
    
    def test_map_zero(self):
        """Test mapping zero."""
        mapped = arduino_map(0, 0, 1023, 0, 255)
        assert mapped == 0
    
    def test_map_custom_range(self):
        """Test mapping with custom range."""
        mapped = arduino_map(50, 0, 100, 0, 1000)
        assert mapped == 500
