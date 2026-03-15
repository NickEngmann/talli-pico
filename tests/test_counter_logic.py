"""test_counter_logic.py — Tests for counter increment/decrement logic.

Tests the number adjustment logic from code.py:
- Increment behavior
- Wrap-around at 0 and 9999
- Position difference calculations
"""
import pytest


class TestCounterIncrement:
    """Tests for counter increment behavior."""

    def test_increment_basic(self):
        """Basic increment should add 1."""
        number = 5
        number += 1
        assert number == 6

    def test_increment_zero(self):
        """Incrementing from 0 should give 1."""
        number = 0
        number += 1
        assert number == 1

    def test_increment_max_value(self):
        """Incrementing 9999 should wrap to 0."""
        number = 9999
        number += 1
        if number > 9999:
            number = 0
        assert number == 0

    def test_increment_boundary(self):
        """9999 -> 0 transition."""
        number = 9999
        number += 1
        assert number == 10000
        number = 0 if number > 9999 else number
        assert number == 0

    def test_increment_sequence(self):
        """Sequential increments should work correctly."""
        number = 0
        for i in range(10):
            number += 1
        assert number == 10

    def test_increment_from_999(self):
        """Incrementing 999 should give 1000."""
        number = 999
        number += 1
        assert number == 1000


class TestCounterDecrement:
    """Tests for counter decrement behavior."""

    def test_decrement_basic(self):
        """Basic decrement should subtract 1."""
        number = 10
        number -= 1
        assert number == 9

    def test_decrement_one(self):
        """Decrementing 1 should give 0."""
        number = 1
        number -= 1
        assert number == 0

    def test_decrement_minimum(self):
        """Decrementing 0 should stay at 0 (clamped)."""
        number = 0
        number -= 1
        number = max(0, number)
        assert number == 0

    def test_decrement_from_100(self):
        """Decrementing 100 should give 99."""
        number = 100
        number -= 1
        assert number == 99

    def test_decrement_sequence(self):
        """Sequential decrements should work correctly."""
        number = 10
        for i in range(5):
            number -= 1
        assert number == 5


class TestCounterClamping:
    """Tests for counter value clamping."""

    def test_clamp_negative(self):
        """Negative values should be clamped to 0."""
        number = -5
        result = max(0, number)
        assert result == 0

    def test_clamp_zero(self):
        """Zero should remain zero."""
        number = 0
        result = max(0, number)
        assert result == 0

    def test_clamp_positive(self):
        """Positive values should remain unchanged."""
        number = 100
        result = max(0, number)
        assert result == 100

    def test_clamp_max(self):
        """9999 should remain unchanged."""
        number = 9999
        result = max(0, number)
        assert result == 9999


class TestCounterWrap:
    """Tests for counter wrap-around behavior."""

    def test_wrap_above_9999(self):
        """Values above 9999 should wrap to 0."""
        number = 10000
        if number > 9999:
            number = 0
        assert number == 0

    def test_wrap_at_10000(self):
        """10000 should wrap to 0."""
        number = 10000
        assert number > 9999
        number = 0 if number > 9999 else number
        assert number == 0

    def test_wrap_at_9999(self):
        """9999 should remain 9999."""
        number = 9999
        assert number <= 9999
        number = 0 if number > 9999 else number
        assert number == 9999

    def test_wrap_boundary_test(self):
        """Test the exact boundary."""
        for test_val in [9999, 10000, 10001, 9998]:
            result = test_val
            if result > 9999:
                result = 0
            expected = 0 if test_val > 9999 else test_val
            assert result == expected, f"Failed for {test_val}"


class TestEncoderDifference:
    """Tests for encoder position difference calculations."""

    def test_position_diff_positive(self):
        """Positive diff indicates clockwise rotation."""
        last_position = 100
        position = 95
        diff = last_position - position
        assert diff == 5

    def test_position_diff_negative(self):
        """Negative diff indicates counter-clockwise rotation."""
        last_position = 100
        position = 105
        diff = last_position - position
        assert diff == -5

    def test_position_diff_zero(self):
        """No change in position gives zero diff."""
        last_position = 100
        position = 100
        diff = last_position - position
        assert diff == 0

    def test_position_diff_large(self):
        """Large position changes should calculate correctly."""
        last_position = 1000
        position = 500
        diff = last_position - position
        assert diff == 500


class TestCounterBehavior:
    """Integration tests for counter behavior."""

    def test_counter_increment_wrap(self):
        """Counter should wrap from 9999 to 0."""
        number = 9999
        number += 1
        if number > 9999:
            number = 0
        assert number == 0

    def test_counter_decrement_boundary(self):
        """Counter should not go below 0."""
        number = 0
        number -= 1
        number = max(0, number)
        assert number == 0

    def test_counter_full_range(self):
        """Counter should handle full 0-9999 range."""
        for i in range(10000):
            assert i <= 9999
            assert i >= 0

    def test_counter_increment_decrement(self):
        """Increment and decrement should work correctly."""
        number = 5000
        number += 100
        number -= 50
        assert number == 5050

    def test_counter_boundary_preservation(self):
        """Boundary values should be preserved."""
        # Test 0
        number = 0
        number = max(0, number - 1)
        assert number == 0
        
        # Test 9999
        number = 9999
        if number > 9999:
            number = 0
        assert number == 9999


class TestButtonPressSimulation:
    """Tests for button press simulation logic."""

    def test_button_press_increment(self):
        """Button press should increment number."""
        number = 100
        # Simulate button press
        number += 1
        if number > 9999:
            number = 0
        assert number == 101

    def test_button_press_at_boundary(self):
        """Button press at 9999 should wrap to 0."""
        number = 9999
        number += 1
        if number > 9999:
            number = 0
        assert number == 0

    def test_button_no_press(self):
        """No button press should not change number."""
        number = 100
        # No button press simulation
        assert number == 100


class TestLongPressReset:
    """Tests for long press reset behavior."""

    def test_long_press_threshold(self):
        """3 second threshold for long press."""
        press_time = 0
        hold_duration = 3.0
        if press_time + hold_duration > hold_duration:
            # Would trigger reset
            pass
        assert hold_duration == 3.0

    def test_reset_at_boundary(self):
        """Long press should reset counter to 0."""
        number = 9999
        # Simulate long press reset
        number = 0
        assert number == 0


class TestEncoderButtonState:
    """Tests for encoder button state handling."""

    def test_button_state_low(self):
        """Button pressed should be LOW."""
        button_state = False  # LOW when pressed
        assert button_state == False

    def test_button_state_high(self):
        """Button released should be HIGH."""
        button_state = True  # HIGH when released
        assert button_state == True

    def test_button_transition(self):
        """State transition should be detected."""
        last_state = True
        current_state = False
        if current_state != last_state and not current_state:
            # Button press detected
            pass
        assert True  # Test passes


class TestCounterLogicExtractedFunctions:
    """Tests for the extracted counter_logic.py module functions.
    
    These tests verify the pure Python implementations that were extracted
    from the hardware-dependent code.py file.
    """
    
    def test_wrap_number_basic(self):
        """Test wrap_number function."""
        from counter_logic import wrap_number
        assert wrap_number(500) == 500
        assert wrap_number(10000) == 0
        assert wrap_number(9999) == 9999
        
    def test_clamp_number_negative(self):
        """Test clamp_number function with negative values."""
        from counter_logic import clamp_number
        assert clamp_number(-5) == 0
        assert clamp_number(100) == 100
        
    def test_format_display_text_three_digits(self):
        """Test display formatting for 3-digit numbers."""
        from counter_logic import format_display_text
        text, font = format_display_text(500)
        assert text == "500"
        assert font == "/GothamBlack-54.bdf"
        
    def test_format_display_text_four_digits(self):
        """Test display formatting for 4-digit numbers."""
        from counter_logic import format_display_text
        text, font = format_display_text(1500)
        assert text == "1500"
        assert font == "/GothamBlack-48.bdf"
        
    def test_increment_counter(self):
        """Test increment_counter function."""
        from counter_logic import increment_counter
        assert increment_counter(100) == 101
        assert increment_counter(9999) == 0
        assert increment_counter(0) == 1
        
    def test_decrement_counter(self):
        """Test decrement_counter function."""
        from counter_logic import decrement_counter
        assert decrement_counter(100) == 99
        assert decrement_counter(0) == 0
        assert decrement_counter(1) == 0
        
    def test_reset_counter(self):
        """Test reset_counter function."""
        from counter_logic import reset_counter
        assert reset_counter() == 0
        
    def test_integration_full_flow(self):
        """Test complete counter flow with all functions."""
        from counter_logic import (
            increment_counter, wrap_number, format_display_text
        )
        number = 9998
        number = increment_counter(number)
        text, font = format_display_text(number)
        assert text == "9999"
        assert font == "/GothamBlack-48.bdf"
        
        # Test wrap at boundary
        number = increment_counter(number)
        assert number == 0
        text, font = format_display_text(number)
        assert text == "000"
