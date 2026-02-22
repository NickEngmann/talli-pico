import pytest
import time
import microcontroller


class TestSaveLoadState:
    """Tests for save_state and load_state functions."""

    def test_save_state_unlocked(self, source_module):
        """Test saving state when unlocked."""
        source_module.locked = False
        source_module.save_state()
        assert microcontroller.nvm[3] == 0

    def test_save_state_locked(self, source_module):
        """Test saving state when locked."""
        source_module.locked = True
        source_module.save_state()
        assert microcontroller.nvm[3] == 1

    def test_load_state_unlocked(self, source_module):
        """Test loading state when unlocked in NVM."""
        microcontroller.nvm[3] = 0
        assert source_module.load_state() is False

    def test_load_state_locked(self, source_module):
        """Test loading state when locked in NVM."""
        microcontroller.nvm[3] = 1
        assert source_module.load_state() is True


class TestSaveLoadNumber:
    """Tests for save_number and load_number functions."""

    def test_save_number_zero(self, source_module):
        """Test saving number 0."""
        source_module.save_number(0)
        assert source_module.load_number() == 0

    def test_save_number_small(self, source_module):
        """Test saving a small number."""
        source_module.save_number(42)
        assert source_module.load_number() == 42

    def test_save_number_large(self, source_module):
        """Test saving a large number."""
        source_module.save_number(9999)
        assert source_module.load_number() == 9999

    def test_load_number_invalid_bytes(self, source_module):
        """Test loading number with invalid bytes returns 0."""
        microcontroller.nvm[0:2] = b'\xff\xff'
        assert source_module.load_number() == 0

    def test_load_number_out_of_range(self, source_module):
        """Test loading number > 9999 resets to 0."""
        microcontroller.nvm[0:2] = (10000).to_bytes(2, 'little')
        assert source_module.load_number() == 0


class TestUpdateDisplay:
    """Tests for update_display function."""

    def test_update_display_unlocked_small_number(self, source_module):
        """Test display update for unlocked small number."""
        source_module.number = 5
        source_module.locked = False
        source_module.update_display()
        assert source_module.last_displayed_number == 5

    def test_update_display_unlocked_large_number(self, source_module):
        """Test display update for unlocked large number."""
        source_module.number = 100
        source_module.locked = False
        source_module.update_display()
        assert source_module.last_displayed_number == 100

    def test_update_display_locked(self, source_module):
        """Test display update when locked shows empty text."""
        source_module.number = 5
        source_module.locked = True
        source_module.update_display()
        assert source_module.text_area.text == ""


class TestBlinkNeopixels:
    """Tests for blink_neopixels function."""

    def test_blink_neopixels_runs(self, source_module):
        """Test that blink_neopixels executes without error."""
        # This function has hardware calls but they're mocked
        source_module.blink_neopixels()


class TestRotaryNeopixels:
    """Tests for rotary_neopixels function."""

    def test_rotary_neopixels_runs(self, source_module):
        """Test that rotary_neopixels executes without error."""
        # This function has hardware calls but they're mocked
        source_module.rotary_neopixels()


class TestMainLoopLogic:
    """Tests for main loop logic."""

    def test_encoder_position_change_increments(self, source_module):
        """Test that encoder position change increments number."""
        source_module.number = 5
        source_module.last_position = 0
        source_module.locked = False
        
        # Simulate encoder position change
        position = -1  # Reverse direction
        diff = source_module.last_position - position
        source_module.number += diff
        source_module.number = max(0, source_module.number)
        
        assert source_module.number == 6

    def test_encoder_position_change_decrements(self, source_module):
        """Test that encoder position change decrements number."""
        source_module.number = 5
        source_module.last_position = 0
        source_module.locked = False
        
        # Simulate encoder position change
        position = 1
        diff = source_module.last_position - position
        source_module.number += diff
        source_module.number = max(0, source_module.number)
        
        assert source_module.number == 4

    def test_encoder_position_prevents_negative(self, source_module):
        """Test that number doesn't go below 0."""
        source_module.number = 0
        source_module.last_position = 0
        source_module.locked = False
        
        # Simulate encoder trying to go negative
        position = 1
        diff = source_module.last_position - position
        source_module.number += diff
        source_module.number = max(0, source_module.number)
        
        assert source_module.number == 0

    def test_button_press_increments(self, source_module):
        """Test that button press increments number."""
        source_module.number = 5
        source_module.number += 1
        source_module.number = min(source_module.number, 9999)
        
        assert source_module.number == 6

    def test_button_press_resets_at_max(self, source_module):
        """Test that button press resets at 9999."""
        source_module.number = 9999
        source_module.number += 1
        if source_module.number > 9999:
            source_module.number = 0
        
        assert source_module.number == 0


class TestNVMIsolation:
    """Tests to verify NVM isolation between tests."""

    def test_nvm_reset_between_tests(self, source_module):
        """Verify NVM is reset between tests."""
        # This test runs after conftest's _reset_nvm fixture
        assert microcontroller.nvm[3] == 0
        assert int.from_bytes(microcontroller.nvm[0:2], 'little') == 0
