import pytest
import microcontroller
from unittest.mock import MagicMock, patch


def test_save_and_load_state(source_module):
    """Test saving and loading lock state to NVM."""
    # Test saving locked state
    source_module.locked = True
    source_module.save_state()
    assert microcontroller.nvm[3] == 1
    
    # Test saving unlocked state
    source_module.locked = False
    source_module.save_state()
    assert microcontroller.nvm[3] == 0
    
    # Test loading state
    microcontroller.nvm[3] = 1
    assert source_module.load_state() == True
    
    microcontroller.nvm[3] = 0
    assert source_module.load_state() == False


def test_save_and_load_number(source_module):
    """Test saving and loading counter number to NVM."""
    # Test saving number
    source_module.save_number(123)
    loaded = source_module.load_number()
    assert loaded == 123
    
    # Test saving larger number
    source_module.save_number(9999)
    loaded = source_module.load_number()
    assert loaded == 9999
    
    # Test reset for out-of-range number
    microcontroller.nvm[0:2] = (10000).to_bytes(2, 'little')
    loaded = source_module.load_number()
    assert loaded == 0


def test_update_display_locked(source_module):
    """Test display update when locked."""
    # Mock display and text_area
    mock_display = MagicMock()
    mock_text_area = MagicMock()
    mock_text_group = MagicMock()
    
    source_module.display = mock_display
    source_module.text_area = mock_text_area
    source_module.text_group = mock_text_group
    source_module.locked = True
    source_module.number = 123
    
    source_module.update_display()
    
    # When locked, text should be empty
    mock_text_area.text = ""
    mock_display.root_group = mock_text_group
    mock_display.refresh.assert_called()


def test_update_display_unlocked(source_module):
    """Test display update when unlocked."""
    # Mock display and text_area
    mock_display = MagicMock()
    mock_text_area = MagicMock()
    mock_text_group = MagicMock()
    
    source_module.display = mock_display
    source_module.text_area = mock_text_area
    source_module.text_group = mock_text_group
    source_module.locked = False
    source_module.number = 50
    
    source_module.update_display()
    
    # When unlocked, text should show number
    assert mock_text_area.text == "050"
    mock_display.root_group = mock_text_group
    mock_display.refresh.assert_called()


def test_update_display_over_1000(source_module):
    """Test display update for numbers over 1000."""
    # Mock display and text_area
    mock_display = MagicMock()
    mock_text_area = MagicMock()
    mock_text_group = MagicMock()
    
    source_module.display = mock_display
    source_module.text_area = mock_text_area
    source_module.text_group = mock_text_group
    source_module.locked = False
    source_module.number = 1234
    
    source_module.update_display()
    
    # When number > 1000, format with 4 digits
    assert mock_text_area.text == "1234"


def test_blink_neopixels(source_module):
    """Test neopixel blinking function."""
    # This function initializes and deinitializes neopixels
    # We just need to ensure it runs without error
    try:
        source_module.blink_neopixels()
    except Exception as e:
        pytest.fail(f"blink_neopixels raised exception: {e}")


def test_rotary_neopixels(source_module):
    """Test rotary neopixels function."""
    # This function initializes and deinitializes neopixels
    # We just need to ensure it runs without error
    try:
        source_module.rotary_neopixels()
    except Exception as e:
        pytest.fail(f"rotary_neopixels raised exception: {e}")


def test_batch_display_update(source_module):
    """Test the BatchDisplayUpdate context manager."""
    mock_display = MagicMock()
    mock_display.auto_refresh = True
    
    with source_module.BatchDisplayUpdate(mock_display) as batch:
        assert mock_display.auto_refresh == False
    
    # After context, auto_refresh should be restored
    assert mock_display.auto_refresh == True
    mock_display.refresh.assert_called()


def test_load_number_invalid_bytes(source_module):
    """Test load_number with invalid bytes."""
    # Set up invalid bytes that would cause ValueError
    microcontroller.nvm[0:2] = b'\xff\xff'
    result = source_module.load_number()
    assert result == 0


def test_save_number_edge_cases(source_module):
    """Test save_number with edge cases."""
    # Test saving 0
    source_module.save_number(0)
    assert source_module.load_number() == 0
    
    # Test saving maximum expected value
    source_module.save_number(9999)
    assert source_module.load_number() == 9999


def test_update_display_last_displayed_number(source_module):
    """Test that last_displayed_number is updated correctly."""
    # Mock display and text_area
    mock_display = MagicMock()
    mock_text_area = MagicMock()
    mock_text_group = MagicMock()
    
    source_module.display = mock_display
    source_module.text_area = mock_text_area
    source_module.text_group = mock_text_group
    source_module.locked = False
    source_module.number = 42
    source_module.last_displayed_number = 0
    
    source_module.update_display()
    
    # last_displayed_number should be updated to current number
    assert source_module.last_displayed_number == 42
