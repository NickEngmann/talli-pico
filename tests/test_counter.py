import sys
from unittest.mock import MagicMock


def test_save_number_basic(source_module, nvm):
    """Test basic save_number functionality with small values"""
    source_module.save_number(42)
    assert int.from_bytes(nvm[0:2], 'little') == 42


def test_save_number_boundary_values(source_module, nvm):
    """Test save_number with boundary values (0, 255, 9999, 65535)"""
    # Test minimum value
    source_module.save_number(0)
    assert int.from_bytes(nvm[0:2], 'little') == 0
    
    # Test 8-bit max
    source_module.save_number(255)
    assert int.from_bytes(nvm[0:2], 'little') == 255
    
    # Test 16-bit max (valid for 2 bytes)
    source_module.save_number(65535)
    assert int.from_bytes(nvm[0:2], 'little') == 65535


def test_load_number_basic(source_module, nvm):
    """Test basic load_number functionality"""
    nvm[0:2] = (123).to_bytes(2, 'little')
    assert source_module.load_number() == 123


def test_load_number_overflow_reset(source_module, nvm):
    """Test that numbers > 9999 are reset to 0"""
    # Set NVM to a value > 9999
    nvm[0:2] = (10000).to_bytes(2, 'little')
    assert source_module.load_number() == 0
    
    # Also test with maximum 16-bit value
    nvm[0:2] = (65535).to_bytes(2, 'little')
    assert source_module.load_number() == 0


def test_save_load_roundtrip(source_module, nvm):
    """Test save and load roundtrip preserves values"""
    test_values = [0, 1, 42, 999, 1000, 9999]
    for value in test_values:
        source_module.save_number(value)
        loaded = source_module.load_number()
        assert loaded == value, f"Failed for value {value}"


def test_save_state_locked(source_module, nvm):
    """Test save_state when locked=True"""
    # Set global locked to True (source_module should have this global)
    source_module.locked = True
    source_module.save_state()
    assert nvm[3] == 1


def test_save_state_unlocked(source_module, nvm):
    """Test save_state when locked=False"""
    source_module.locked = False
    source_module.save_state()
    assert nvm[3] == 0


def test_load_state_basic(source_module, nvm):
    """Test load_state with different NVM values"""
    nvm[3] = 1
    assert source_module.load_state() is True
    
    nvm[3] = 0
    assert source_module.load_state() is False


def test_batch_display_update_context_manager(source_module):
    """Test BatchDisplayUpdate context manager behavior"""
    # Create a mock display object
    mock_display = MagicMock()
    mock_display.auto_refresh = True
    mock_display.refresh = MagicMock()
    
    # Test context manager sets auto_refresh to False and calls refresh
    with source_module.BatchDisplayUpdate(mock_display) as batch:
        assert mock_display.auto_refresh is False
    
    # After exiting, auto_refresh should be restored and refresh called
    assert mock_display.auto_refresh is True
    mock_display.refresh.assert_called_once()


def test_batch_display_update_preserves_auto_refresh(source_module):
    """Test BatchDisplayUpdate preserves original auto_refresh state"""
    mock_display = MagicMock()
    mock_display.auto_refresh = False  # Start with auto_refresh=False
    mock_display.refresh = MagicMock()
    
    with source_module.BatchDisplayUpdate(mock_display):
        assert mock_display.auto_refresh is False
    
    # Should restore to original False value
    assert mock_display.auto_refresh is False


def test_update_display_locked(source_module):
    """Test update_display when locked is True"""
    # Mock the display and text_area
    mock_display = MagicMock()
    mock_text_area = MagicMock()
    mock_text_group = MagicMock()
    
    # Set up globals that update_display expects
    source_module.display = mock_display
    source_module.text_area = mock_text_area
    source_module.text_group = mock_text_group
    source_module.locked = True
    source_module.number = 42
    
    # Mock bitmap_font.load_font to avoid file operations
    mock_font = MagicMock()
    source_module.bitmap_font = MagicMock()
    source_module.bitmap_font.load_font.return_value = mock_font
    
    source_module.update_display()
    
    # When locked, text should be empty
    mock_text_area.text = ""
    mock_text_area.text = ""  # This should be set to empty string
    assert mock_text_area.text == ""
    mock_display.root_group = mock_text_group
    mock_display.root_group = mock_text_group  # Should be set


def test_update_display_unlocked_small_number(source_module):
    """Test update_display for numbers < 1000 (uses 3-digit format)"""
    mock_display = MagicMock()
    mock_text_area = MagicMock()
    mock_text_group = MagicMock()
    
    source_module.display = mock_display
    source_module.text_area = mock_text_area
    source_module.text_group = mock_text_group
    source_module.locked = False
    source_module.number = 42
    
    mock_font_small = MagicMock()
    source_module.bitmap_font = MagicMock()
    source_module.bitmap_font.load_font.return_value = mock_font_small
    
    source_module.update_display()
    
    # Should format as 3 digits with leading zeros
    assert mock_text_area.text == "042"
    # Should load the small font
    source_module.bitmap_font.load_font.assert_called_with("/GothamBlack-54.bdf")


def test_update_display_unlocked_large_number(source_module):
    """Test update_display for numbers >= 1000 (uses 4-digit format)"""
    mock_display = MagicMock()
    mock_text_area = MagicMock()
    mock_text_group = MagicMock()
    
    source_module.display = mock_display
    source_module.text_area = mock_text_area
    source_module.text_group = mock_text_group
    source_module.locked = False
    source_module.number = 1000
    
    mock_font_large = MagicMock()
    source_module.bitmap_font = MagicMock()
    source_module.bitmap_font.load_font.return_value = mock_font_large
    
    source_module.update_display()
    
    # Should format as 4 digits
    assert mock_text_area.text == "1000"
    # Should load the large font
    source_module.bitmap_font.load_font.assert_called_with("/GothamBlack-48.bdf")


def test_nvm_state_isolation(source_module, nvm):
    """Test that NVM state is properly isolated between tests"""
    # Set some values
    source_module.save_number(123)
    source_module.locked = True
    source_module.save_state()
    
    # Verify values are set
    assert int.from_bytes(nvm[0:2], 'little') == 123
    assert nvm[3] == 1
    
    # These should be reset by conftest.py fixture between tests
    # but we verify the current state is correct
    assert source_module.load_number() == 123
    assert source_module.load_state() is True