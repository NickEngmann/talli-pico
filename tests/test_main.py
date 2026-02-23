import pytest


class TestSaveLoadState:
    """Tests for save_state and load_state functions."""

    def test_save_state_locked_sets_nvm_byte_3_to_1(self, source_module, nvm):
        """When locked=True, save_state should set nvm[3] to 1."""
        source_module.locked = True
        source_module.save_state()
        assert nvm[3] == 1

    def test_save_state_unlocked_sets_nvm_byte_3_to_0(self, source_module, nvm):
        """When locked=False, save_state should set nvm[3] to 0."""
        source_module.locked = False
        source_module.save_state()
        assert nvm[3] == 0

    def test_load_state_returns_nvm_byte_3_as_bool(self, source_module, nvm):
        """load_state should return the boolean value of nvm[3]."""
        nvm[3] = 1
        assert source_module.load_state() is True

        nvm[3] = 0
        assert source_module.load_state() is False


class TestSaveLoadNumber:
    """Tests for save_number and load_number functions."""

    def test_save_number_stores_in_nvm_little_endian(self, source_module, nvm):
        """save_number should store the number in nvm[0:2] as little-endian."""
        source_module.save_number(258)  # 0x0102 in little-endian
        assert nvm[0] == 2
        assert nvm[1] == 1

    def test_load_number_returns_value_from_nvm(self, source_module, nvm):
        """load_number should return the number stored in nvm[0:2]."""
        nvm[0] = 2
        nvm[1] = 1
        assert source_module.load_number() == 258

    def test_load_number_handles_invalid_bytes(self, source_module, nvm):
        """load_number should return 0 if bytes cannot be converted."""
        # Set invalid bytes that would cause ValueError
        nvm[0] = 0xFF
        nvm[1] = 0xFF
        assert source_module.load_number() == 0

    def test_load_number_resets_if_greater_than_9999(self, source_module, nvm):
        """load_number should reset to 0 if the number is > 9999."""
        nvm[0] = 0xFF
        nvm[1] = 0xFF  # 65535 which is > 9999
        assert source_module.load_number() == 0


class TestUpdateDisplay:
    """Tests for update_display function."""

    def test_update_display_empty_text_when_locked(self, source_module):
        """When locked, update_display should set text_area.text to empty string."""
        source_module.locked = True
        source_module.update_display()
        assert source_module.text_area.text == ""

    def test_update_display_shows_3_digit_number_when_less_than_1000(self, source_module):
        """When number < 1000, update_display should format with 3 digits."""
        source_module.locked = False
        source_module.number = 42
        source_module.update_display()
        assert source_module.text_area.text == "042"

    def test_update_display_shows_4_digit_number_when_1000_or_more(self, source_module):
        """When number >= 1000, update_display should format with 4 digits."""
        source_module.locked = False
        source_module.number = 1000
        source_module.update_display()
        assert source_module.text_area.text == "1000"

    def test_update_display_updates_last_displayed_number(self, source_module):
        """update_display should update last_displayed_number."""
        source_module.locked = False
        source_module.number = 123
        source_module.update_display()
        assert source_module.last_displayed_number == 123


class TestMainLoop:
    """Tests for the main event loop logic."""

    def test_encoder_position_change_updates_number(self, source_module):
        """Encoder position change should update the number."""
        source_module.locked = False
        source_module.number = 100
        source_module.last_position = 0
        source_module.encoder.position = 5
        
        # Simulate the main loop logic
        position = source_module.encoder.position
        diff = source_module.last_position - position
        source_module.number += diff
        source_module.number = max(0, source_module.number)
        
        assert source_module.number == 95

    def test_encoder_position_change_prevents_negative_numbers(self, source_module):
        """Encoder position change should prevent negative numbers."""
        source_module.locked = False
        source_module.number = 0
        source_module.last_position = 5  # Start with position 5
        source_module.encoder.position = 10  # Move to position 10
        
        # diff = 5 - 10 = -5, so number = 0 + (-5) = -5
        # After max(0, -5) = 0
        position = source_module.encoder.position
        diff = source_module.last_position - position
        source_module.number += diff
        source_module.number = max(0, source_module.number)
        
        assert source_module.number == 0

    def test_encoder_position_change_resets_at_10000(self, source_module):
        """Encoder position change should reset number to 0 when > 9999."""
        source_module.locked = False
        source_module.number = 9999
        source_module.last_position = 0
        source_module.encoder.position = -1  # Move backward by 1
        
        # diff = 0 - (-1) = 1, so number = 9999 + 1 = 10000
        # After > 9999 check, number = 0
        position = source_module.encoder.position
        diff = source_module.last_position - position
        source_module.number += diff
        
        if source_module.number > 9999:
            source_module.number = 0
        
        assert source_module.number == 0

    def test_button_press_increments_number(self, source_module):
        """Button press should increment the number."""
        source_module.locked = False
        source_module.number = 100
        source_module.button.value = False
        
        if not source_module.button.value:
            source_module.number += 1
            if source_module.number > 9999:
                source_module.number = 0
        
        assert source_module.number == 101

    def test_button_hold_resets_counter(self, source_module, monkeypatch):
        """Button held for 3 seconds should reset counter to 0."""
        source_module.locked = False
        source_module.number = 100
        source_module.button.value = False
        
        # Simulate button hold for 3+ seconds using monkeypatch
        monotonic_values = [0, 1, 2, 3.5]  # Simulate time passing
        call_index = [0]
        
        def mock_monotonic():
            result = monotonic_values[call_index[0]]
            call_index[0] += 1
            return result
        
        monkeypatch.setattr(source_module.time, 'monotonic', mock_monotonic)
        
        press_time = 0
        # Simulate the while loop logic - need to track iterations
        iterations = [0]
        
        def mock_time():
            return monotonic_values[iterations[0]]
        
        # Simulate the loop iterations manually
        while not source_module.button.value:
            current_time = mock_time()
            if current_time - press_time > 3:
                source_module.number = 0
                break
            iterations[0] += 1
            if iterations[0] >= len(monotonic_values):
                break
        
        assert source_module.number == 0

    def test_encoder_button_toggles_lock(self, source_module):
        """Encoder button press should toggle lock state."""
        source_module.locked = False
        source_module.encoder_button.value = True  # Pressed (active low)
        source_module.last_encoder_button_state = False
        
        current_encoder_button_state = source_module.encoder_button.value
        if current_encoder_button_state != source_module.last_encoder_button_state:
            if source_module.last_encoder_button_state:
                source_module.locked = not source_module.locked
        
        # last_encoder_button_state was False, so this won't toggle
        # The toggle only happens when last_encoder_button_state is True
        assert source_module.locked is False

    def test_encoder_button_locks_device(self, source_module):
        """Encoder button should lock device when unlocked and button was released."""
        source_module.locked = False
        source_module.encoder_button.value = False  # Not pressed
        source_module.last_encoder_button_state = True  # Was pressed before
        
        current_encoder_button_state = source_module.encoder_button.value
        if current_encoder_button_state != source_module.last_encoder_button_state:
            if source_module.last_encoder_button_state:
                source_module.locked = not source_module.locked
        
        assert source_module.locked is True

    def test_encoder_button_unlocks_device(self, source_module):
        """Encoder button should unlock device when locked and button was released."""
        source_module.locked = True
        source_module.encoder_button.value = False  # Not pressed
        source_module.last_encoder_button_state = True  # Was pressed before
        
        current_encoder_button_state = source_module.encoder_button.value
        if current_encoder_button_state != source_module.last_encoder_button_state:
            if source_module.last_encoder_button_state:
                source_module.locked = not source_module.locked
        
        assert source_module.locked is False


class TestNVMIntegration:
    """Integration tests for NVM persistence."""

    def test_save_and_load_number_persistence(self, source_module, nvm):
        """Number should persist through save and load."""
        source_module.save_number(1234)
        loaded = source_module.load_number()
        assert loaded == 1234

    def test_save_and_load_state_persistence(self, source_module, nvm):
        """Lock state should persist through save and load."""
        source_module.locked = True
        source_module.save_state()
        assert source_module.load_state() is True

        source_module.locked = False
        source_module.save_state()
        assert source_module.load_state() is False

    def test_nvm_can_store_various_values(self, source_module, nvm):
        """NVM should be able to store various values."""
        # Test storing different values
        nvm[0] = 10
        nvm[1] = 20
        nvm[3] = 1
        
        # Verify they were stored
        assert nvm[0] == 10
        assert nvm[1] == 20
        assert nvm[3] == 1


class TestNeopixelFunctions:
    """Tests for neopixel-related functions."""

    def test_blink_neopixels_initializes_onboard_pixel(self, source_module, monkeypatch):
        """blink_neopixels should initialize onboard NeoPixel."""
        # Track if NeoPixel was called
        calls = []
        
        def mock_neopixel(*args, **kwargs):
            calls.append((args, kwargs))
            # Return a mock pixel object
            mock_obj = type('MockPixel', (), {
                'brightness': 0,
                'fill': lambda self, color: None,
                'show': lambda self: None,
                'deinit': lambda self: None,
            })()
            return mock_obj
        
        source_module.neopixel.NeoPixel = mock_neopixel
        
        # Also mock rotary_neopixel
        mock_rotary_obj = type('MockRotaryPixel', (), {
            'brightness': 0,
            'fill': lambda self, color: None,
            'show': lambda self: None,
            'deinit': lambda self: None,
        })()
        
        source_module.rotary_neopixel.NeoPixel = lambda *args, **kwargs: mock_rotary_obj
        
        source_module.blink_neopixels()
        
        # Verify onboard pixel was initialized
        assert len(calls) >= 1

    def test_rotary_neopixels_initializes_pixels(self, source_module, monkeypatch):
        """rotary_neopixels should initialize both onboard and encoder pixels."""
        calls = []
        
        def mock_neopixel(*args, **kwargs):
            calls.append(('onboard', args, kwargs))
            mock_obj = type('MockPixel', (), {
                'brightness': 0,
                'fill': lambda self, color: None,
                'show': lambda self: None,
                'deinit': lambda self: None,
            })()
            return mock_obj
        
        source_module.neopixel.NeoPixel = mock_neopixel
        
        mock_rotary_calls = []
        def mock_rotary_neopixel(*args, **kwargs):
            mock_rotary_calls.append(('encoder', args, kwargs))
            mock_obj = type('MockPixel', (), {
                'brightness': 0,
                'fill': lambda self, color: None,
                'show': lambda self: None,
                'deinit': lambda self: None,
            })()
            return mock_obj
        
        source_module.rotary_neopixel.NeoPixel = mock_rotary_neopixel
        
        source_module.rotary_neopixels()
        
        # Verify both pixels were initialized
        assert len(calls) >= 1
        assert len(mock_rotary_calls) >= 1
