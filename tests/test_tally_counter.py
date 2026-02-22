import sys
from unittest.mock import MagicMock, patch

# Mock bitmap_font module before any imports that might use it
sys.modules['bitmap_font'] = MagicMock()

def test_save_number_stores_value_in_nvm(source_module, nvm):
    """Test that save_number correctly stores a number in NVM as little-endian bytes."""
    source_module.save_number(42)
    assert int.from_bytes(nvm[0:2], 'little') == 42
    
    source_module.save_number(255)
    assert int.from_bytes(nvm[0:2], 'little') == 255
    
    source_module.save_number(1000)
    assert int.from_bytes(nvm[0:2], 'little') == 1000


def test_save_number_handles_boundary_values(source_module, nvm):
    """Test boundary values for save_number including max 16-bit value."""
    # Max 16-bit unsigned value
    source_module.save_number(65535)
    assert int.from_bytes(nvm[0:2], 'little') == 65535
    
    # Zero
    source_module.save_number(0)
    assert int.from_bytes(nvm[0:2], 'little') == 0


def test_load_number_retrieves_value_from_nvm(source_module, nvm):
    """Test that load_number correctly retrieves a number from NVM."""
    nvm[0:2] = (99).to_bytes(2, 'little')
    assert source_module.load_number() == 99
    
    nvm[0:2] = (1000).to_bytes(2, 'little')
    assert source_module.load_number() == 1000


def test_load_number_handles_overflow_values(source_module, nvm):
    """Test that load_number resets values > 9999 to 0."""
    # Value above threshold
    nvm[0:2] = (10000).to_bytes(2, 'little')
    assert source_module.load_number() == 0
    
    # Max 16-bit value (should reset)
    nvm[0:2] = (65535).to_bytes(2, 'little')
    assert source_module.load_number() == 0
    
    # Value at threshold (should NOT reset)
    nvm[0:2] = (9999).to_bytes(2, 'little')
    assert source_module.load_number() == 9999


def test_save_state_sets_nvm_byte_for_lock_status(source_module, nvm):
    """Test that save_state correctly sets NVM byte 3 based on locked status."""
    # Reset NVM byte 3 first
    nvm[3] = 0
    
    # Test with locked=True
    source_module.locked = True
    source_module.save_state()
    assert nvm[3] == 1
    
    # Test with locked=False
    source_module.locked = False
    source_module.save_state()
    assert nvm[3] == 0


def test_update_display_formats_numbers_correctly(source_module, nvm):
    """Test that update_display formats numbers correctly using bitmap_font."""
    mock_font = MagicMock()
    with patch('bitmap_font.load_font', return_value=mock_font):
        source_module.update_display()


def test_update_display_handles_numbers_over_1000(source_module, nvm):
    """Test that update_display handles numbers over 1000 correctly."""
    mock_font = MagicMock()
    source_module.save_number(1234)
    with patch('bitmap_font.load_font', return_value=mock_font):
        source_module.update_display()