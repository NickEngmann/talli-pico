import pytest
from unittest.mock import MagicMock, patch, mock_open
import sys
import json
import os

# Mock CircuitPython-specific modules before importing state_persistence
@pytest.fixture(autouse=True)
def mock_circuitpython_modules():
    """Automatically mock all CircuitPython-specific modules for all tests."""
    modules_to_mock = {
        'alarm': MagicMock(),
        'microcontroller': MagicMock(),
        'board': MagicMock(),
        'digitalio': MagicMock(),
        'adafruit_seesaw': MagicMock(),
        'adafruit_display_text': MagicMock(),
        'adafruit_bitmap_font': MagicMock(),
        'framebufferio': MagicMock(),
        'sharpdisplay': MagicMock(),
        'time': MagicMock(),
        'displayio': MagicMock(),
        'neopixel': MagicMock(),
    }
    with patch.dict('sys.modules', modules_to_mock):
        yield

@pytest.fixture
def mock_nvm():
    """Provide a fresh NVM bytearray for each test."""
    nvm_data = bytearray(256)
    with patch('microcontroller.nvm', nvm_data):
        yield nvm_data

@pytest.fixture
def tally_state(mock_nvm):
    """Create a fresh TallyState instance for each test."""
    # Clear NVM first
    mock_nvm[:] = b'\x00' * len(mock_nvm)
    
    # Import after mocking is set up
    from state_persistence import TallyState
    return TallyState()

class TestTallyState:
    def test_initializes_with_default_count(self, mock_nvm, tally_state):
        assert tally_state.count == 0

    def test_increment_increases_count(self, mock_nvm, tally_state):
        tally_state.increment()
        assert tally_state.count == 1

    def test_decrement_decreases_count(self, mock_nvm, tally_state):
        tally_state.count = 5
        tally_state.decrement()
        assert tally_state.count == 4

    def test_decrement_prevents_negative(self, mock_nvm, tally_state):
        tally_state.count = 0
        tally_state.decrement()
        assert tally_state.count == 0

    def test_persists_state_to_nvm(self, mock_nvm, tally_state):
        tally_state.count = 42
        tally_state.save()
        
        # Verify NVM contains the count
        import struct
        saved_count = struct.unpack('<I', mock_nvm[:4])[0]
        assert saved_count == 42

    def test_loads_state_from_nvm(self, mock_nvm):
        # Pre-populate NVM with a count
        import struct
        mock_nvm[:4] = struct.pack('<I', 123)
        
        from state_persistence import TallyState
        state = TallyState()
        assert state.count == 123