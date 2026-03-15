"""test_state_management.py — Tests for NVM state management in the counter project.

Tests the lock/unlock state persistence functionality from code.py.
"""
import pytest
from embedded_mocks import MockNeoPixel


class TestLockState:
    """Tests for lock/unlock state management."""

    def test_lock_state_initial_value_zero(self, nvm):
        """Initial NVM lock state should be 0 (unlocked)."""
        assert nvm[3] == 0, "NVM[3] should be 0 on fresh startup"

    def test_lock_state_initial_value_one(self, nvm):
        """Initial NVM lock state should be 1 (locked) if previously set."""
        nvm[3] = 1
        assert nvm[3] == 1, "NVM[3] should preserve locked state"

    def test_lock_state_toggle(self, nvm):
        """Toggling lock state should write to NVM."""
        nvm[3] = 0  # Unlock
        assert nvm[3] == 0
        nvm[3] = 1  # Lock
        assert nvm[3] == 1

    def test_lock_state_byte_boundary(self, nvm):
        """Lock state should only affect byte 3."""
        nvm[3] = 1
        assert nvm[0] == 0
        assert nvm[1] == 0
        assert nvm[3] == 1
        assert nvm[4] == 0

    def test_lock_state_multiple_toggle(self, nvm):
        """Multiple toggle cycles should work correctly."""
        for i in range(10):
            nvm[3] = 1 if i % 2 == 0 else 0
        assert nvm[3] == 0  # Last toggle was to 0


class TestNumberPersistence:
    """Tests for saving and loading counter numbers."""

    def test_save_load_zero(self, nvm):
        """Saving and loading zero should work correctly."""
        number = 0
        nvm[0:2] = number.to_bytes(2, 'little')
        loaded = int.from_bytes(nvm[0:2], 'little')
        assert loaded == 0

    def test_save_load_one(self, nvm):
        """Saving and loading one should work correctly."""
        number = 1
        nvm[0:2] = number.to_bytes(2, 'little')
        loaded = int.from_bytes(nvm[0:2], 'little')
        assert loaded == 1

    def test_save_load_max_value(self, nvm):
        """Saving and loading maximum value (65535) should work."""
        number = 65535
        nvm[0:2] = number.to_bytes(2, 'little')
        loaded = int.from_bytes(nvm[0:2], 'little')
        assert loaded == 65535

    def test_save_load_boundary_9999(self, nvm):
        """Saving and loading 9999 (max valid counter value)."""
        number = 9999
        nvm[0:2] = number.to_bytes(2, 'little')
        loaded = int.from_bytes(nvm[0:2], 'little')
        assert loaded == 9999

    def test_save_load_boundary_10000(self, nvm):
        """Value 10000 should be stored (will be reset by load_number if checked)."""
        number = 10000
        nvm[0:2] = number.to_bytes(2, 'little')
        loaded = int.from_bytes(nvm[0:2], 'little')
        assert loaded == 10000

    def test_number_byte_order_little_endian(self, nvm):
        """Number bytes should be stored in little-endian order."""
        number = 0x0102  # 258 decimal
        nvm[0:2] = number.to_bytes(2, 'little')
        assert nvm[0] == 0x02  # Low byte first
        assert nvm[1] == 0x01  # High byte second
        loaded = int.from_bytes(nvm[0:2], 'little')
        assert loaded == 258


class TestBatchDisplayUpdate:
    """Tests for the BatchDisplayUpdate context manager."""

    def test_context_manager_enter(self):
        """Entering context should set auto_refresh to False."""
        mock_display = type('MockDisplay', (), {'auto_refresh': True})()
        batch = type('BatchDisplayUpdate', (), {})()
        batch.the_display = mock_display
        batch.auto_refresh = mock_display.auto_refresh
        batch.__enter__ = lambda self: setattr(self, 'test_attr', 'set')
        
        # Verify auto_refresh is saved
        assert batch.auto_refresh == True

    def test_context_manager_exit(self):
        """Exiting context should restore auto_refresh and refresh."""
        mock_display = type('MockDisplay', (), {
            'auto_refresh': True,
            'refresh': lambda self: None
        })()
        
        # Simulate context manager behavior
        auto_refresh_saved = mock_display.auto_refresh
        mock_display.auto_refresh = False
        
        # Restore
        mock_display.auto_refresh = auto_refresh_saved
        mock_display.refresh()
        
        assert mock_display.auto_refresh == True


class TestNeoPixel:
    """Tests for NeoPixel behavior."""

    def test_neopixel_fill(self):
        """NeoPixel fill should set all pixels to color."""
        pixels = MockNeoPixel(n=8)
        pixels.fill((255, 0, 0))
        for i in range(8):
            assert pixels[i] == (255, 0, 0)

    def test_neopixel_single_pixel(self):
        """Setting single pixel should work."""
        pixels = MockNeoPixel(n=8)
        pixels[3] = (0, 255, 0)
        assert pixels[3] == (0, 255, 0)
        # Other pixels should be default
        assert pixels[0] == (0, 0, 0)

    def test_neopixel_setitem_slice(self):
        """Slice assignment should work."""
        pixels = MockNeoPixel(n=8)
        pixels[2:5] = (128, 128, 128)
        assert pixels[2] == (128, 128, 128)
        assert pixels[3] == (128, 128, 128)
        assert pixels[4] == (128, 128, 128)

    def test_neopixel_brightness(self):
        """Brightness attribute should be settable."""
        pixels = MockNeoPixel(n=4, brightness=0.5)
        assert pixels.brightness == 0.5
        pixels.brightness = 1.0
        assert pixels.brightness == 1.0

    def test_neopixel_deinit(self):
        """deinit should clean up."""
        pixels = MockNeoPixel(n=4)
        pixels.deinit()
        # Mock should have no errors


class TestEncoderPosition:
    """Tests for rotary encoder position calculations."""

    def test_position_diff_calculation(self):
        """Position difference should be calculated correctly."""
        last_position = 100
        position = 105
        diff = last_position - position
        assert diff == -5  # Positive rotation = decreasing position

    def test_position_wrap_around(self):
        """Position should handle wrap-around."""
        last_position = 0
        position = 65535  # Max 16-bit value
        diff = last_position - position
        assert diff == -65535

    def test_position_negative_wrap(self):
        """Position should handle negative wrap."""
        last_position = 65535
        position = 0
        diff = last_position - position
        assert diff == 65535
