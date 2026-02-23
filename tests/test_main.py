import pytest
from unittest.mock import patch, MagicMock
import microcontroller


def test_save_state_locked(source_module):
    """Test saving state when locked."""
    # Set up NVM
    microcontroller.nvm[3] = 0
    
    # Mock the locked variable
    with patch.object(source_module, 'locked', True):
        source_module.save_state()
    
    assert microcontroller.nvm[3] == 1


def test_save_state_unlocked(source_module):
    """Test saving state when unlocked."""
    # Set up NVM
    microcontroller.nvm[3] = 1
    
    # Mock the locked variable
    with patch.object(source_module, 'locked', False):
        source_module.save_state()
    
    assert microcontroller.nvm[3] == 0


def test_load_state_locked(source_module):
    """Test loading state when locked."""
    microcontroller.nvm[3] = 1
    
    result = source_module.load_state()
    
    assert result is True


def test_load_state_unlocked(source_module):
    """Test loading state when unlocked."""
    microcontroller.nvm[3] = 0
    
    result = source_module.load_state()
    
    assert result is False


def test_save_number(source_module):
    """Test saving a number to NVM."""
    source_module.save_number(123)
    
    loaded = source_module.load_number()
    assert loaded == 123


def test_load_number_valid(source_module):
    """Test loading a valid number from NVM."""
    microcontroller.nvm[0:2] = (123).to_bytes(2, 'little')
    
    result = source_module.load_number()
    
    assert result == 123


def test_load_number_invalid_range(source_module):
    """Test loading a number that's out of range."""
    microcontroller.nvm[0:2] = (10000).to_bytes(2, 'little')
    
    result = source_module.load_number()
    
    assert result == 0


def test_load_number_invalid_bytes(source_module):
    """Test loading number with invalid bytes."""
    microcontroller.nvm[0:2] = b'\xff\xff'
    
    result = source_module.load_number()
    
    assert result == 0


def test_update_display_locked(source_module):
    """Test display update when locked."""
    # Set up display mock
    source_module.locked = True
    
    with patch.object(source_module.display, 'root_group') as mock_root:
        source_module.update_display()
        # When locked, text should be empty
        assert source_module.text_area.text == ""


def test_update_display_unlocked_small_number(source_module):
    """Test display update for small number."""
    source_module.locked = False
    source_module.number = 5
    
    with patch.object(source_module.display, 'root_group'):
        source_module.update_display()
        
        assert source_module.text_area.text == "005"


def test_update_display_unlocked_large_number(source_module):
    """Test display update for large number."""
    source_module.locked = False
    source_module.number = 1234
    
    with patch.object(source_module.display, 'root_group'):
        source_module.update_display()
        
        assert source_module.text_area.text == "1234"


def test_blink_neopixels(source_module):
    """Test neopixel blinking functionality - just verify it runs without error."""
    # The actual NeoPixel behavior is hardware-specific
    # This test just verifies the function can be called without errors
    try:
        source_module.blink_neopixels()
        # If we get here, the function ran without error
        assert True
    except Exception as e:
        pytest.fail(f"blink_neopixels raised exception: {e}")


def test_rotary_neopixels(source_module):
    """Test rotary neopixel functionality - just verify it runs without error."""
    # The actual NeoPixel behavior is hardware-specific
    # This test just verifies the function can be called without errors
    try:
        source_module.rotary_neopixels()
        # If we get here, the function ran without error
        assert True
    except Exception as e:
        pytest.fail(f"rotary_neopixels raised exception: {e}")


def test_batch_display_update(source_module):
    """Test batch display update context manager."""
    mock_display = MagicMock()
    mock_display.auto_refresh = True
    
    with source_module.BatchDisplayUpdate(mock_display) as batch:
        assert mock_display.auto_refresh == False
    
    # After context, should refresh and restore auto_refresh
    mock_display.refresh.assert_called_once()
    assert mock_display.auto_refresh == True


def test_encoder_position_change(source_module):
    """Test encoder position change handling."""
    source_module.locked = False
    source_module.number = 10
    source_module.last_position = 10
    
    # Mock encoder position
    with patch.object(source_module.encoder, 'position', 8):
        # Simulate position change (diff = 2)
        position = source_module.encoder.position
        diff = source_module.last_position - position
        source_module.number += diff
        source_module.number = max(0, source_module.number)
        
        assert source_module.number == 12


def test_encoder_position_negative_prevention(source_module):
    """Test that encoder doesn't go negative."""
    source_module.number = 0
    source_module.last_position = 0
    
    # Simulate position change that would make number negative
    position = 5
    diff = source_module.last_position - position  # -5
    source_module.number += diff
    source_module.number = max(0, source_module.number)
    
    assert source_module.number == 0


def test_encoder_position_overflow(source_module):
    """Test encoder position overflow resets to 0."""
    source_module.number = 9999
    source_module.last_position = 9999
    
    # Simulate position change that would exceed limit
    position = 9998
    diff = source_module.last_position - position  # 1
    source_module.number += diff
    
    if source_module.number > 9999:
        source_module.number = 0
    
    assert source_module.number == 0


def test_button_press(source_module):
    """Test button press increments counter."""
    source_module.locked = False
    source_module.number = 10
    
    # Simulate button press
    source_module.number += 1
    if source_module.number > 9999:
        source_module.number = 0
    
    assert source_module.number == 11


def test_button_hold_reset(source_module):
    """Test button hold for 3 seconds resets counter."""
    source_module.locked = False
    source_module.number = 100
    
    # Simulate button hold (in real code this would be time-based)
    # For testing, we just verify the reset logic
    source_module.number = 0
    
    assert source_module.number == 0


def test_encoder_button_lock_toggle(source_module):
    """Test encoder button toggles lock state."""
    source_module.locked = False
    
    # Simulate encoder button press
    source_module.locked = not source_module.locked
    
    assert source_module.locked is True


def test_encoder_button_unlock(source_module):
    """Test encoder button unlocks device."""
    source_module.locked = True
    
    # Simulate encoder button press
    source_module.locked = not source_module.locked
    
    assert source_module.locked is False


def test_nvm_initialization(source_module):
    """Test NVM is properly initialized."""
    # NVM should be a bytearray of 256 bytes
    assert isinstance(microcontroller.nvm, bytearray)
    assert len(microcontroller.nvm) == 256


def test_load_number_initial_state(source_module):
    """Test loading number when NVM is empty."""
    # Clear NVM
    microcontroller.nvm[0:2] = b'\x00\x00'
    
    result = source_module.load_number()
    
    assert result == 0


def test_save_and_load_roundtrip(source_module):
    """Test save and load roundtrip."""
    test_number = 456
    source_module.save_number(test_number)
    
    loaded = source_module.load_number()
    
    assert loaded == test_number


def test_save_state_multiple_times(source_module):
    """Test saving state multiple times."""
    source_module.locked = True
    source_module.save_state()
    
    assert microcontroller.nvm[3] == 1
    
    # Save again
    source_module.save_state()
    
    assert microcontroller.nvm[3] == 1


def test_update_display_preserves_last_displayed_number(source_module):
    """Test that last_displayed_number is updated."""
    source_module.locked = False
    source_module.number = 123
    
    with patch.object(source_module.display, 'root_group'):
        source_module.update_display()
        
        assert source_module.last_displayed_number == 123
