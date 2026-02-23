"""test_code_improvements.py — Tests for code.py improvements."""

import pytest


def test_save_load_number(source_module):
    """Test that save_number and load_number work correctly."""
    # Test saving and loading a valid number
    source_module.save_number(123)
    result = source_module.load_number()
    assert result == 123


def test_save_load_number_edge_cases(source_module):
    """Test edge cases for save/load number."""
    # Test saving 0
    source_module.save_number(0)
    assert source_module.load_number() == 0
    
    # Test saving maximum value
    source_module.save_number(9999)
    assert source_module.load_number() == 9999


def test_save_load_state(source_module):
    """Test that save_state and load_state work correctly."""
    # Test saving locked state
    source_module.locked = True
    source_module.save_state()
    assert source_module.load_state() == True
    
    # Test saving unlocked state
    source_module.locked = False
    source_module.save_state()
    assert source_module.load_state() == False


def test_update_display_formats(source_module):
    """Test that update_display formats numbers correctly."""
    # Test number < 1000 (should use 3-digit format)
    source_module.number = 42
    source_module.update_display()
    assert source_module.text_area.text == "042"
    
    # Test number >= 1000 (should use 4-digit format)
    source_module.number = 1234
    source_module.update_display()
    assert source_module.text_area.text == "1234"


def test_number_clamping(source_module):
    """Test that clamp_number helper function works correctly."""
    # Test clamping to 0 for negative values
    assert source_module.clamp_number(-5) == 0
    
    # Test clamping to 0 for values over 9999
    assert source_module.clamp_number(10000) == 0
    
    # Test clamping within valid range
    assert source_module.clamp_number(500) == 500
    assert source_module.clamp_number(0) == 0
    assert source_module.clamp_number(9999) == 9999


def test_batch_display_update(source_module):
    """Test that BatchDisplayUpdate context manager works."""
    # Create a mock display
    class MockDisplay:
        def __init__(self):
            self.auto_refresh = True
            self.refreshed = False
        
        def refresh(self):
            self.refreshed = True
    
    mock_display = MockDisplay()
    
    with source_module.BatchDisplayUpdate(mock_display) as ctx:
        assert mock_display.auto_refresh == False
        assert ctx.the_display == mock_display
    
    assert mock_display.refreshed == True
    assert mock_display.auto_refresh == True
