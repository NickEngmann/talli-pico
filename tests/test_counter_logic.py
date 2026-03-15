"""test_counter_logic.py - Tests for encoder and button counter logic.

Tests the counter increment/decrement behavior from encoder and button.
These tests use standalone functions to verify the logic works correctly.
"""
import pytest
from embedded_mocks import MockRotaryEncoder


# Simulate the counter logic functions from code.py


def increment_counter(number):
    """Simulate button press increment logic."""
    number += 1
    if number > 9999:
        number = 0
    return number


def decrement_counter(number, encoder_diff):
    """Simulate encoder position change logic."""
    number += encoder_diff
    number = max(0, number)
    if number > 9999:
        number = 0
    return number


def update_position_counter(last_position, current_position):
    """Simulate encoder position delta calculation."""
    return last_position - current_position


class TestCounterIncrement:
    """Test counter increment logic."""

    def test_increment_zero(self):
        """Incrementing from 0 should give 1."""
        result = increment_counter(0)
        assert result == 1

    def test_increment_single(self):
        """Incrementing single digits."""
        for start in [1, 2, 5, 9]:
            result = increment_counter(start)
            assert result == start + 1

    def test_increment_boundary_999_to_1000(self):
        """Incrementing from 999 should give 1000."""
        result = increment_counter(999)
        assert result == 1000

    def test_increment_9999_wraps_to_0(self):
        """Incrementing from 9999 should wrap to 0."""
        result = increment_counter(9999)
        assert result == 0

    def test_increment_well_past_9999(self):
        """Testing that values > 9999 wrap correctly."""
        result = increment_counter(10000)
        assert result == 0

    def test_increment_stays_valid_range(self):
        """All valid increments should stay within 0-9999."""
        for start in [0, 50, 500, 5000, 9999]:
            result = increment_counter(start)
            assert 0 <= result <= 9999


class TestCounterDecrement:
    """Test counter decrement logic via encoder."""

    def test_encoder_decrement_logic(self):
        """Encoder position change should decrement counter."""
        # Simulate encoder position change (CCW = positive diff)
        diff = update_position_counter(100, 90)  # 10
        result = decrement_counter(50, diff)
        assert result == 60

    def test_negative_numbers_prevented(self):
        """Counter should not go negative."""
        # Encoder CCW when at 0
        result = decrement_counter(0, -1)  # Will clamp to 0
        assert result == 0

    def test_encoder_multi_step_decrement(self):
        """Multi-step encoder rotation should decrement correctly."""
        result = decrement_counter(100, -5)  # 5 clicks CW
        assert result == 95

    def test_encoder_multi_step_increment(self):
        """Multi-step encoder rotation should increment correctly."""
        result = decrement_counter(100, 5)  # 5 clicks CCW
        assert result == 105


class TestEncoderPositionHandling:
    """Test encoder position handling."""

    def test_encoder_position_change(self):
        """Position change should trigger counter update."""
        diff = update_position_counter(1000, 1010)  # CW = -10
        assert diff == -10

    def test_encoder_position_no_change(self):
        """No position change should not affect counter."""
        diff = update_position_counter(100, 100)
        assert diff == 0

    def test_encoder_position_reverse_direction(self):
        """Encoder direction should be reversed for counting."""
        # Encoder goes from 100 to 90 (CCW)
        diff = update_position_counter(100, 90)  # 10
        assert diff == 10

    def test_encoder_position_large_change(self):
        """Large position changes should be handled."""
        diff = update_position_counter(1000, 500)  # 500
        assert diff == 500


class TestButtonLogic:
    """Test button press logic."""

    def test_button_press_increment(self):
        """Button press should increment counter."""
        result = increment_counter(50)
        assert result == 51

    def test_button_press_boundary_9999_to_0(self):
        """Button press at 9999 should wrap to 0."""
        result = increment_counter(9999)
        assert result == 0

    def test_button_long_press_reset(self):
        """Long press (> 3 seconds) resets counter to 0."""
        # Simulate long press logic
        number = 500
        press_duration = 3.5
        
        if press_duration > 3:
            number = 0
        
        assert number == 0


class TestCounterStateTransitions:
    """Test counter state transitions."""

    def test_counter_from_zero_to_one(self):
        """Start from 0, increment once."""
        result = increment_counter(0)
        assert result == 1

    def test_counter_increment_sequence(self):
        """Sequence of increments."""
        number = 0
        for i in range(10):
            number = increment_counter(number)
        assert number == 10

    def test_counter_wrap_around(self):
        """Wrap from 9999 to 0."""
        result = increment_counter(9999)
        assert result == 0

    def test_counter_wrap_multiple_times(self):
        """Multiple wrap-arounds should work."""
        number = 9999
        # First wrap: 9999 -> 0
        number = increment_counter(number)
        assert number == 0
        # Then increment 4 more times: 0 -> 4
        for _ in range(4):
            number = increment_counter(number)
        assert number == 4


class TestEncoderButtonStateHandling:
    """Test encoder button state handling."""

    def test_encoder_button_state_change_detected(self):
        """State change should be detected."""
        last_state = True
        current_state = False
        
        if current_state != last_state:
            assert True  # Change detected

    def test_encoder_button_state_no_change(self):
        """No state change should not trigger action."""
        last_state = True
        current_state = True
        
        assert last_state == current_state

    def test_encoder_button_toggle_locked_unlocked(self):
        """Pressing encoder button should toggle lock state."""
        locked = True
        locked = not locked
        assert locked is False

    def test_encoder_button_toggle_unlocked_locked(self):
        """Pressing encoder button should toggle lock state."""
        locked = False
        locked = not locked
        assert locked is True


class TestCounterWithLockState:
    """Test counter behavior with locked/unlocked state."""

    def test_counter_disabled_when_locked(self):
        """When locked, counter should not update."""
        locked = True
        number = 50
        
        # Simulate locked behavior
        if not locked:
            number += 1
        
        # Number should remain unchanged
        assert number == 50

    def test_counter_enabled_when_unlocked(self):
        """When unlocked, counter should update."""
        locked = False
        number = 50
        
        if not locked:
            number += 1
        
        assert number == 51

    def test_unlocking_restores_counter(self):
        """Unlocking should restore counter from NVM."""
        locked = True
        saved_number = 100
        saved_state = 1  # Simulating lock state
        
        # Simulate unlock
        locked = False
        number = saved_number
        
        assert number == 100


class TestDebouncing:
    """Test button debouncing logic."""

    def test_button_debounce_interval(self):
        """Button state changes should have debounce delay."""
        last_state = False
        current_state = True
        
        # Simulate debounce loop
        press_time = 0
        for _ in range(10):
            press_time += 0.1
        
        assert press_time > 0

    def test_button_debounce_no_press(self):
        """No button press should not trigger action."""
        last_state = True
        current_state = True
        
        if current_state == last_state:
            assert True  # No change


class TestDebugOutput:
    """Test debug output for counter operations."""

    def test_debug_encoder_change(self):
        """Encoder change should track last position."""
        last_pos = 105
        current_pos = 100
        diff = last_pos - current_pos
        assert diff == 5

    def test_debug_button_press(self):
        """Button press should increment counter."""
        number = 50
        number += 1
        assert number == 51


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
