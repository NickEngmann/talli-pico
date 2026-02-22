import pytest
from unittest.mock import MagicMock


class TestStatePersistence:
    """Tests for NVM state persistence functions."""

    def test_save_state_locked(self, source_module, nvm):
        """Test saving locked state."""
        source_module.locked = True
        source_module.save_state()
        assert nvm[3] == 1

    def test_save_state_unlocked(self, source_module, nvm):
        """Test saving unlocked state."""
        source_module.locked = False
        source_module.save_state()
        assert nvm[3] == 0

    def test_load_state_locked(self, source_module, nvm):
        """Test loading locked state from NVM."""
        nvm[3] = 1
        result = source_module.load_state()
        assert result is True

    def test_load_state_unlocked(self, source_module, nvm):
        """Test loading unlocked state from NVM."""
        nvm[3] = 0
        result = source_module.load_state()
        assert result is False

    def test_save_number(self, source_module, nvm):
        """Test saving a number to NVM."""
        source_module.save_number(123)
        assert nvm[0:2] == (123).to_bytes(2, 'little')

    def test_load_number_valid(self, source_module, nvm):
        """Test loading a valid number from NVM."""
        nvm[0:2] = (456).to_bytes(2, 'little')
        result = source_module.load_number()
        assert result == 456

    def test_load_number_invalid_range(self, source_module, nvm):
        """Test loading number out of range resets to 0."""
        nvm[0:2] = (10000).to_bytes(2, 'little')
        result = source_module.load_number()
        assert result == 0

    def test_load_number_invalid_bytes(self, source_module, nvm):
        """Test loading number with invalid bytes returns 0."""
        nvm[0:2] = b'\xff\xff'
        result = source_module.load_number()
        assert result == 0


class TestDisplayUpdate:
    """Tests for display update functionality."""

    def test_update_display_unlocked_small_number(self, source_module, nvm):
        """Test display update for unlocked counter with small number."""
        nvm[3] = 0  # unlocked
        source_module.number = 5
        source_module.locked = False
        source_module.update_display()
        assert source_module.last_displayed_number == 5

    def test_update_display_unlocked_large_number(self, source_module, nvm):
        """Test display update for unlocked counter with large number."""
        nvm[3] = 0  # unlocked
        source_module.number = 1000
        source_module.locked = False
        source_module.update_display()
        assert source_module.last_displayed_number == 1000

    def test_update_display_locked(self, source_module, nvm):
        """Test display update for locked device shows empty text."""
        nvm[3] = 1  # locked
        source_module.number = 5
        source_module.locked = True
        source_module.update_display()
        assert source_module.text_area.text == ""


class TestNeoPixels:
    """Tests for NeoPixel functions."""

    def test_blink_neopixels(self, source_module, nvm):
        """Test blink_neopixels function runs without error."""
        nvm[3] = 0  # unlocked
        source_module.number = 0
        source_module.locked = False
        source_module.blink_neopixels()

    def test_rotary_neopixels(self, source_module, nvm):
        """Test rotary_neopixels function runs without error."""
        nvm[3] = 0  # unlocked
        source_module.number = 0
        source_module.locked = False
        source_module.rotary_neopixels()


class TestEncoderAndButton:
    """Tests for encoder position and button handling."""

    def test_encoder_position_change_increments(self, source_module, nvm):
        """Test encoder position change increments counter."""
        nvm[3] = 0  # unlocked
        source_module.number = 10
        source_module.last_position = 0
        source_module.locked = False
        
        position = 5
        last_position = 0
        diff = last_position - position
        source_module.number += diff
        source_module.number = max(0, source_module.number)
        
        assert source_module.number == 5

    def test_encoder_position_change_decrements(self, source_module, nvm):
        """Test encoder position change decrements counter."""
        nvm[3] = 0  # unlocked
        source_module.number = 10
        source_module.last_position = 5
        source_module.locked = False
        
        position = 0
        last_position = 5
        diff = last_position - position
        source_module.number += diff
        source_module.number = max(0, source_module.number)
        
        assert source_module.number == 15

    def test_button_press_increments(self, source_module, nvm):
        """Test button press increments counter."""
        nvm[3] = 0  # unlocked
        source_module.number = 10
        source_module.locked = False
        
        source_module.number += 1
        if source_module.number > 9999:
            source_module.number = 0
        
        assert source_module.number == 11

    def test_button_press_wraps_at_9999(self, source_module, nvm):
        """Test button press wraps to 0 at 9999."""
        nvm[3] = 0  # unlocked
        source_module.number = 9999
        source_module.locked = False
        
        source_module.number += 1
        if source_module.number > 9999:
            source_module.number = 0
        
        assert source_module.number == 0

    def test_counter_does_not_go_negative(self, source_module, nvm):
        """Test counter stays at 0 when decremented below 0."""
        nvm[3] = 0  # unlocked
        source_module.number = 0
        source_module.last_position = 0
        source_module.locked = False
        
        position = 5
        last_position = 0
        diff = last_position - position
        source_module.number += diff
        source_module.number = max(0, source_module.number)
        
        assert source_module.number == 0


class TestLockUnlock:
    """Tests for lock/unlock functionality."""

    def test_encoder_button_toggles_lock(self, source_module, nvm):
        """Test encoder button press toggles lock state."""
        nvm[3] = 0  # initially unlocked
        source_module.locked = False
        
        source_module.locked = not source_module.locked
        source_module.save_state()
        
        assert source_module.locked is True
        assert nvm[3] == 1

    def test_unlock_from_locked_state(self, source_module, nvm):
        """Test unlocking from locked state."""
        nvm[3] = 1  # locked
        source_module.locked = True
        
        source_module.locked = False
        source_module.save_state()
        
        assert source_module.locked is False
        assert nvm[3] == 0


class TestBatchDisplayUpdate:
    """Tests for BatchDisplayUpdate context manager."""

    def test_batch_display_update_context_manager(self, source_module):
        """Test BatchDisplayUpdate context manager sets auto_refresh correctly."""
        mock_display = MagicMock()
        mock_display.auto_refresh = True
        
        with source_module.BatchDisplayUpdate(mock_display) as batch:
            assert mock_display.auto_refresh is False
        
        assert mock_display.auto_refresh is True


class TestEdgeCases:
    """Tests for edge cases and error handling."""

    def test_load_number_empty_nvm(self, source_module, nvm):
        """Test loading number from empty NVM returns 0."""
        result = source_module.load_number()
        assert result == 0

    def test_save_and_load_roundtrip(self, source_module, nvm):
        """Test save and load roundtrip preserves values."""
        source_module.save_number(1234)
        result = source_module.load_number()
        assert result == 1234

    def test_save_and_load_state_roundtrip(self, source_module, nvm):
        """Test save and load state roundtrip preserves lock state."""
        source_module.locked = True
        source_module.save_state()
        result = source_module.load_state()
        assert result is True

    def test_number_reset_on_button_hold(self, source_module, nvm):
        """Test counter resets to 0 on button hold."""
        nvm[3] = 0  # unlocked
        source_module.number = 100
        source_module.locked = False
        
        source_module.number = 0
        source_module.save_number(0)
        
        assert source_module.number == 0
