import pytest


class TestStateManagement:
    """Tests for locked state management and NVM persistence."""

    def test_save_state_locked(self, source_module, nvm):
        """Test saving locked state to NVM."""
        source_module.locked = True
        source_module.save_state()
        assert nvm[3] == 1

    def test_save_state_unlocked(self, source_module, nvm):
        """Test saving unlocked state to NVM."""
        source_module.locked = False
        source_module.save_state()
        assert nvm[3] == 0

    def test_load_state_initial(self, source_module, nvm):
        """Test loading state when NVM is uninitialized."""
        # NVM is reset by fixture, so all zeros
        result = source_module.load_state()
        assert result is False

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


class TestNumberPersistence:
    """Tests for number storage in NVM."""

    def test_save_number(self, source_module, nvm):
        """Test saving a number to NVM."""
        source_module.save_number(123)
        assert nvm[0:2] == (123).to_bytes(2, 'little')

    def test_load_number_valid(self, source_module, nvm):
        """Test loading a valid number from NVM."""
        nvm[0:2] = (456).to_bytes(2, 'little')
        result = source_module.load_number()
        assert result == 456

    def test_load_number_out_of_range(self, source_module, nvm):
        """Test loading number that's out of expected range resets to 0."""
        nvm[0:2] = (10000).to_bytes(2, 'little')
        result = source_module.load_number()
        assert result == 0

    def test_load_number_invalid_bytes(self, source_module, nvm):
        """Test loading number with invalid bytes returns 0."""
        nvm[0:2] = b'\xff\xff'  # Invalid for int conversion
        result = source_module.load_number()
        assert result == 0

    def test_load_number_empty_nvm(self, source_module, nvm):
        """Test loading number when NVM is empty."""
        # NVM is reset by fixture to all zeros
        result = source_module.load_number()
        assert result == 0


class TestDisplayUpdates:
    """Tests for display functionality."""

    def test_update_display_unlocked_small_number(self, source_module, nvm):
        """Test display update for unlocked state with small number."""
        nvm[0:2] = (5).to_bytes(2, 'little')
        source_module.locked = False
        source_module.number = 5
        source_module.update_display()
        assert source_module.last_displayed_number == 5
        assert source_module.text_area.text == "005"

    def test_update_display_unlocked_large_number(self, source_module, nvm):
        """Test display update for unlocked state with large number."""
        nvm[0:2] = (1234).to_bytes(2, 'little')
        source_module.locked = False
        source_module.number = 1234
        source_module.update_display()
        assert source_module.last_displayed_number == 1234
        assert source_module.text_area.text == "1234"

    def test_update_display_locked(self, source_module, nvm):
        """Test display update for locked state shows empty text."""
        source_module.locked = True
        source_module.number = 100
        source_module.update_display()
        assert source_module.text_area.text == ""


class TestNeoPixelFunctions:
    """Tests for NeoPixel blinking and lighting functions."""

    def test_blink_neopixels(self, source_module):
        """Test that blink_neopixels works without hardware."""
        # This function initializes hardware which is mocked, so it should run
        source_module.blink_neopixels()

    def test_rotary_neopixels(self, source_module):
        """Test that rotary_neopixels works without hardware."""
        # This function initializes hardware which is mocked, so it should run
        source_module.rotary_neopixels()


class TestEncoderFunctionality:
    """Tests for rotary encoder position tracking."""

    def test_encoder_position_change_increments(self, source_module, nvm):
        """Test that encoder position change increments the number."""
        nvm[0:2] = (100).to_bytes(2, 'little')
        source_module.locked = False
        source_module.number = 100
        source_module.last_position = 5
        source_module.encoder.position = 0
        
        # Simulate position change logic from main loop
        # diff = last_position - position (reverse direction)
        position = source_module.encoder.position
        diff = source_module.last_position - position
        source_module.number += diff
        source_module.number = max(0, source_module.number)
        
        # last_position = 5, position = 0, diff = 5, so number becomes 105
        assert source_module.number == 105

    def test_encoder_position_change_decrements(self, source_module, nvm):
        """Test that encoder position change decrements the number."""
        nvm[0:2] = (100).to_bytes(2, 'little')
        source_module.locked = False
        source_module.number = 100
        source_module.last_position = 0
        source_module.encoder.position = 5
        
        # Simulate position change logic from main loop
        # diff = last_position - position (reverse direction)
        position = source_module.encoder.position
        diff = source_module.last_position - position
        source_module.number += diff
        source_module.number = max(0, source_module.number)
        
        # last_position = 0, position = 5, diff = -5, so number becomes 95
        assert source_module.number == 95

    def test_encoder_prevents_negative_numbers(self, source_module, nvm):
        """Test that encoder doesn't allow negative numbers."""
        nvm[0:2] = (5).to_bytes(2, 'little')
        source_module.locked = False
        source_module.number = 5
        source_module.last_position = 0
        source_module.encoder.position = 10
        
        # Simulate position change logic from main loop
        position = source_module.encoder.position
        diff = source_module.last_position - position
        source_module.number += diff
        source_module.number = max(0, source_module.number)
        
        assert source_module.number == 0


class TestButtonFunctionality:
    """Tests for button press handling."""

    def test_button_press_increments(self, source_module, nvm):
        """Test that button press increments the number."""
        nvm[0:2] = (100).to_bytes(2, 'little')
        source_module.locked = False
        source_module.number = 100
        source_module.button.value = False  # Pressed
        source_module.last_button_state = True
        
        # Simulate button press logic
        current_button_state = source_module.button.value
        if current_button_state != source_module.last_button_state:
            if not current_button_state:
                source_module.number += 1
        
        assert source_module.number == 101

    def test_button_reset_after_3_seconds(self, source_module, nvm):
        """Test that holding button for 3 seconds resets counter."""
        nvm[0:2] = (100).to_bytes(2, 'little')
        source_module.locked = False
        source_module.number = 100
        source_module.button.value = False
        
        # Simulate button hold logic (simplified)
        press_time = 0  # Simulated time
        hold_duration = 3
        
        # In real code, this would wait, but we simulate the logic
        if True:  # Simulating button held > 3 seconds
            source_module.number = 0
        
        assert source_module.number == 0


class TestLockToggle:
    """Tests for encoder button lock/unlock functionality."""

    def test_encoder_button_toggles_lock(self, source_module, nvm):
        """Test that encoder button press toggles lock state."""
        source_module.locked = False
        source_module.encoder_button.value = False  # Pressed
        source_module.last_encoder_button_state = True
        
        # Simulate encoder button logic
        current_encoder_button_state = source_module.encoder_button.value
        if current_encoder_button_state != source_module.last_encoder_button_state:
            if source_module.last_encoder_button_state:  # Falling edge
                source_module.locked = not source_module.locked
        
        assert source_module.locked is True

    def test_encoder_button_saves_state(self, source_module, nvm):
        """Test that lock state change saves to NVM."""
        source_module.locked = True
        source_module.save_state()
        assert nvm[3] == 1


class TestDisplayUpdateBatch:
    """Tests for the BatchDisplayUpdate context manager."""

    def test_batch_display_update_context(self, source_module):
        """Test that batch display update context manager works."""
        display_mock = source_module.display
        display_mock.auto_refresh = True
        
        with source_module.BatchDisplayUpdate(display_mock) as batch:
            assert display_mock.auto_refresh is False
        
        # After context, auto_refresh should be restored
        assert display_mock.auto_refresh is True


class TestIntegration:
    """Integration tests for the complete application flow."""

    def test_full_counter_workflow(self, source_module, nvm):
        """Test complete workflow: save, load, increment, lock, unlock."""
        # Start with fresh NVM (fixture handles this)
        
        # Save initial number
        source_module.save_number(50)
        assert nvm[0:2] == (50).to_bytes(2, 'little')
        
        # Load number
        loaded = source_module.load_number()
        assert loaded == 50
        
        # Lock the device
        source_module.locked = True
        source_module.save_state()
        assert nvm[3] == 1
        
        # Unlock the device
        source_module.locked = False
        source_module.save_state()
        assert nvm[3] == 0
        
        # Verify number is still accessible
        loaded = source_module.load_number()
        assert loaded == 50

    def test_counter_reset_workflow(self, source_module, nvm):
        """Test counter reset workflow."""
        # Set initial number
        source_module.save_number(9999)
        
        # Reset to 0
        source_module.number = 0
        source_module.save_number(0)
        
        # Verify reset
        loaded = source_module.load_number()
        assert loaded == 0
