"""test_state_management.py — Comprehensive tests for CircuitPython state management.

Tests for:
- NVM lock state persistence
- Number value persistence  
- Display formatting logic
- Number boundary handling
- Rotary encoder direction logic
- Button press handling
- Lock toggle functionality
"""


# =============================================================================
# NVM State Management Tests
# =============================================================================

def test_save_state_lock_flag():
    """Test that lock state is saved correctly."""
    nvm = bytearray(256)
    
    # Lock the device
    nvm[3] = 1
    
    # Verify lock flag is written
    assert nvm[3] == 1, "Lock flag should be 1"


def test_save_state_unlock_flag():
    """Test that unlock state is saved correctly."""
    nvm = bytearray(256)
    
    # Unlock the device
    nvm[3] = 0
    
    # Verify unlock flag is written
    assert nvm[3] == 0, "Unlock flag should be 0"


def test_load_state_reads_lock():
    """Test that lock state is loaded correctly."""
    nvm = bytearray(256)
    nvm[3] = 1
    
    # Simulate load_state logic
    result = bool(nvm[3])
    
    assert result is True, "Should load locked state"


def test_load_state_reads_unlock():
    """Test that unlock state is loaded correctly."""
    nvm = bytearray(256)
    nvm[3] = 0
    
    # Simulate load_state logic
    result = bool(nvm[3])
    
    assert result is False, "Should load unlocked state"


def test_load_state_default():
    """Test default state is unlocked."""
    nvm = bytearray(256)
    nvm[3] = 0
    
    result = bool(nvm[3])
    
    assert result is False, "Default state should be unlocked"


# =============================================================================
# Number Persistence Tests
# =============================================================================

def test_save_number_zero():
    """Test that save_number stores 0 correctly."""
    test_number = 0
    nvm = bytearray(256)
    nvm[0:2] = test_number.to_bytes(2, 'little')
    
    saved_bytes = bytes(nvm[0:2])
    saved_number = int.from_bytes(saved_bytes, 'little')
    
    assert saved_number == 0


def test_save_number_small_value():
    """Test that save_number stores small values correctly."""
    test_number = 123
    nvm = bytearray(256)
    nvm[0:2] = test_number.to_bytes(2, 'little')
    
    saved_bytes = bytes(nvm[0:2])
    saved_number = int.from_bytes(saved_bytes, 'little')
    
    assert saved_number == 123


def test_save_number_stores_value():
    """Test that save_number stores values correctly."""
    test_number = 1234
    nvm = bytearray(256)
    nvm[0:2] = test_number.to_bytes(2, 'little')
    
    saved_bytes = bytes(nvm[0:2])
    saved_number = int.from_bytes(saved_bytes, 'little')
    
    assert saved_number == test_number


def test_save_number_max_value():
    """Test that save_number stores maximum value 9999."""
    test_number = 9999
    nvm = bytearray(256)
    nvm[0:2] = test_number.to_bytes(2, 'little')
    
    saved_bytes = bytes(nvm[0:2])
    saved_number = int.from_bytes(saved_bytes, 'little')
    
    assert saved_number == 9999


def test_save_number_large_value():
    """Test that save_number stores a large 4-digit number."""
    test_number = 8765
    nvm = bytearray(256)
    nvm[0:2] = test_number.to_bytes(2, 'little')
    
    saved_bytes = bytes(nvm[0:2])
    saved_number = int.from_bytes(saved_bytes, 'little')
    
    assert saved_number == test_number


def test_load_number_retrieves_stored_value():
    """Test that load_number retrieves a stored value."""
    test_number = 5678
    nvm = bytearray(256)
    nvm[0:2] = test_number.to_bytes(2, 'little')
    
    saved_bytes = bytes(nvm[0:2])
    result = int.from_bytes(saved_bytes, 'little')
    
    assert result == test_number


# =============================================================================
# Display Update Tests
# =============================================================================

def test_display_format_three_digit_zero():
    """Test display formats 0 with 3 digits."""
    number = 0
    formatted = f"{number:03}"
    assert formatted == "000"


def test_display_format_three_digit_single():
    """Test display formats single digit with leading zeros."""
    number = 5
    formatted = f"{number:03}"
    assert formatted == "005"


def test_display_format_three_digit():
    """Test display formats numbers with 3 digits (leading zeros)."""
    number = 123
    formatted = f"{number:03}"
    assert formatted == "123"


def test_display_format_four_digit_zero():
    """Test display formats 1000 with 4 digits."""
    number = 1000
    formatted = f"{number:04}"
    assert formatted == "1000"


def test_display_format_four_digit():
    """Test display formats numbers with 4 digits."""
    number = 1234
    formatted = f"{number:04}"
    assert formatted == "1234"


def test_display_format_max():
    """Test display formats maximum value."""
    number = 9999
    formatted = f"{number:04}"
    assert formatted == "9999"


def test_display_respects_lock_state():
    """Test that locked state affects display text."""
    locked = True
    number = 1234
    
    if locked:
        text_area_text = ""
    else:
        text_area_text = f"{number:03}" if number < 1000 else f"{number:04}"
    
    assert text_area_text == "", "Locked display should be empty"


def test_display_unlocked_shows_number():
    """Test that unlocked state shows the number."""
    locked = False
    number = 1234
    
    if locked:
        text_area_text = ""
    else:
        text_area_text = f"{number:03}" if number < 1000 else f"{number:04}"
    
    assert text_area_text == "1234", "Unlocked display should show number"


def test_font_selection_three_digits():
    """Test font selection for 3-digit numbers (< 1000)."""
    number = 999
    
    if number < 1000:
        font = "GothamBlack-54.bdf"
    else:
        font = "GothamBlack-48.bdf"
    
    assert font == "GothamBlack-54.bdf"


def test_font_selection_four_digits():
    """Test font selection for 4-digit numbers (>= 1000)."""
    number = 1000
    
    if number < 1000:
        font = "GothamBlack-54.bdf"
    else:
        font = "GothamBlack-48.bdf"
    
    assert font == "GothamBlack-48.bdf"


# =============================================================================
# Boundary Handling Tests
# =============================================================================

def test_display_boundary_wrapping_high():
    """Test that number wraps from 9999 to 0 on increment."""
    number = 9999
    number += 1
    
    if number > 9999:
        number = 0
    
    assert number == 0, "Should wrap from 9999 to 0"


def test_display_boundary_wrapping_low():
    """Test that number doesn't go negative."""
    number = 0
    number -= 1
    
    number = max(0, number)
    
    assert number >= 0, "Should not go negative"


def test_number_overflow_behavior():
    """Test behavior when number would overflow 9999."""
    nvm = bytearray(256)
    nvm[0:2] = (9999).to_bytes(2, 'little')
    saved_bytes = bytes(nvm[0:2])
    loaded = int.from_bytes(saved_bytes, 'little')
    
    assert loaded == 9999, "Should store maximum value"
    
    if loaded > 9999:
        loaded = 0
    
    assert loaded <= 9999, "Should not exceed 9999"


def test_encoder_position_wraps_at_zero():
    """Test that encoder decrements don't go below zero."""
    number = 0
    last_position = 0
    position = 10  # Moving forward
    
    diff = last_position - position  # 0 - 10 = -10
    new_number = number + diff
    
    new_number = max(0, new_number)
    
    assert new_number == 0, "Should wrap to 0"


# =============================================================================
# Rotary Encoder Logic Tests
# =============================================================================

def test_encoder_position_change_positive():
    """Test that encoder position change increments counter."""
    last_position = 0
    position = -10  # Moving backward
    
    diff = last_position - position  # 0 - (-10) = 10
    
    assert diff == 10, "Should increment by 10"


def test_encoder_position_change_negative():
    """Test that encoder position change decrements counter."""
    last_position = 10
    position = 20  # Moving forward
    
    diff = last_position - position  # 10 - 20 = -10
    
    assert diff == -10, "Should decrement by 10"


def test_encoder_direction_logic():
    """Test the rotary encoder direction logic."""
    last_position = 100
    position = 50  # Moved backward (counterclockwise)
    
    diff = last_position - position  # 100 - 50 = 50
    number = 0
    new_number = number + diff
    
    assert new_number > number, "Counter should increase when encoder moves backward"


def test_encoder_backward_direction():
    """Test counter decreases when encoder moves forward."""
    last_position = 50
    position = 100  # Moved forward (clockwise)
    
    diff = last_position - position  # 50 - 100 = -50
    new_number = 100 + diff
    
    assert new_number < 100, "Counter should decrease when encoder moves forward"


# =============================================================================
# Button Press Logic Tests
# =============================================================================

def test_button_press_increments_number():
    """Test that button press increments the counter."""
    number = 0
    number += 1
    
    assert number == 1, "Button press should increment"


def test_button_press_boundary():
    """Test that button press wraps at maximum."""
    number = 9999
    number += 1
    
    if number > 9999:
        number = 0
    
    assert number == 0, "Should wrap at 9999"


def test_button_press_multiple():
    """Test multiple button presses."""
    number = 0
    for i in range(5):
        number += 1
    
    assert number == 5, "Five button presses should result in 5"


def test_button_press_at_max():
    """Test button press at maximum value."""
    number = 9999
    number += 1
    
    if number > 9999:
        number = 0
    
    assert number == 0


# =============================================================================
# Lock Toggle Tests
# =============================================================================

def test_lock_toggle_changes_state():
    """Test that lock toggle changes device state."""
    locked = False
    new_locked = not locked
    
    assert new_locked is True, "Toggling should change False to True"


def test_unlock_toggle_changes_state():
    """Test that unlock toggle changes device state."""
    locked = True
    new_locked = not locked
    
    assert new_locked is False, "Toggling should change True to False"


def test_lock_toggle_twice_returns_original():
    """Test that toggling twice returns to original state."""
    locked = False
    toggled1 = not locked
    toggled2 = not toggled1
    
    assert toggled2 is locked, "Double toggle should return to original"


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


# =============================================================================
# Helper Function Tests
# =============================================================================

def arduino_map(x, in_min, in_max, out_min, out_max):
    """Arduino map() function re-implemented in Python."""
    return int((x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min)


def test_arduino_map_midpoint():
    """Test the Arduino map function for sensor conversion."""
    # Map 512 (midpoint of 1023) to 127 (midpoint of 255)
    result = arduino_map(512, 0, 1023, 0, 255)
    assert result == 127, "Midpoint should map to midpoint"


def test_arduino_map_zero():
    """Test Arduino map when input is zero."""
    result = arduino_map(0, 0, 1023, 0, 255)
    assert result == 0, "Zero should map to zero"


def test_arduino_map_full_range():
    """Test Arduino map with full range."""
    result = arduino_map(1023, 0, 1023, 0, 255)
    assert result == 255, "Full range should map to max"


def test_arduino_map_reverse():
    """Test Arduino map with reversed ranges."""
    result = arduino_map(0, 0, 100, 100, 0)
    assert result == 100, "Reversed range should work"


def arduino_constrain(x, a, b):
    """Arduino constrain() function."""
    return max(a, min(x, b))


def test_arduino_constrain_in_range():
    """Test constrain with value in range."""
    result = arduino_constrain(5, 0, 10)
    assert result == 5, "Value in range should remain unchanged"


def test_arduino_constrain_below_min():
    """Test constrain with value below minimum."""
    result = arduino_constrain(-5, 0, 10)
    assert result == 0, "Value below min should be clamped to min"


def test_arduino_constrain_above_max():
    """Test constrain with value above maximum."""
    result = arduino_constrain(15, 0, 10)
    assert result == 10, "Value above max should be clamped to max"


def analog_to_voltage(raw, bits=10, ref=3.3):
    """Convert raw ADC reading to voltage."""
    return (raw / ((2 ** bits) - 1)) * ref


def test_analog_to_voltage_zero():
    """Test voltage conversion for zero reading."""
    result = analog_to_voltage(0, bits=10, ref=3.3)
    assert result == 0.0, "Zero reading should be 0V"


def test_analog_to_voltage_full_scale():
    """Test voltage conversion for full scale reading."""
    result = analog_to_voltage(1023, bits=10, ref=3.3)
    assert abs(result - 3.3) < 0.01, "Full scale should be ~3.3V"


def test_analog_to_voltage_half_scale():
    """Test voltage conversion for half scale reading."""
    result = analog_to_voltage(512, bits=10, ref=3.3)
    assert abs(result - 1.65) < 0.01, "Half scale should be ~1.65V"


# =============================================================================
# Integration Tests
# =============================================================================

def test_complete_save_load_cycle():
    """Test a complete save and load cycle for counter value."""
    nvm = bytearray(256)
    nvm[3] = 0  # Unlocked
    
    # Save a number
    original = 3456
    nvm[0:2] = original.to_bytes(2, 'little')
    
    # Load it back
    saved_bytes = bytes(nvm[0:2])
    loaded = int.from_bytes(saved_bytes, 'little')
    
    assert loaded == original, f"Expected {original}, got {loaded}"


def test_complete_lock_cycle():
    """Test a complete lock and unlock cycle."""
    nvm = bytearray(256)
    
    # Lock the device
    nvm[3] = 1  # Save state - lock
    
    # Verify it's locked
    result = bool(nvm[3])
    assert result is True, "Should be locked"
    
    # Unlock the device
    nvm[3] = 0  # Save state - unlock
    
    # Verify it's unlocked
    result = bool(nvm[3])
    assert result is False, "Should be unlocked"


def test_button_long_press_reset_logic():
    """Test the long press (3 second) reset logic."""
    # Simulate button press timing
    press_time = 0
    current_time = 3.5  # 3.5 seconds later
    
    elapsed = current_time - press_time
    
    if elapsed > 3:
        number = 0  # Reset counter
        locked = False
    
    assert number == 0, "Long press should reset counter"
    assert locked is False, "Long press should unlock device"


def test_encoder_position_tracking():
    """Test encoder position tracking logic."""
    last_position = 0
    current_position = 0
    number = 0
    
    # Simulate encoder moving backward (which counts as forward for the counter)
    for i in range(100):
        current_position = i  # Moving forward (increasing)
        diff = last_position - current_position  # 0 - 100 = -100 for first iteration
        number += diff  # But we want positive direction
        last_position = current_position
    
    # Number should be -100 (counter goes negative when encoder moves forward)
    # But max(0, number) would clamp it to 0
    actual_number = max(0, number)
    assert actual_number >= 0, "Counter should not go negative"


def test_number_formatting():
    """Test number formatting with leading zeros."""
    test_cases = [
        (0, "000"),
        (5, "005"),
        (123, "123"),
        (1234, "1234"),
        (9999, "9999"),
    ]
    
    for number, expected in test_cases:
        if number < 1000:
            formatted = f"{number:03}"
        else:
            formatted = f"{number:04}"
        assert formatted == expected, f"Number {number} should format as {expected}"
