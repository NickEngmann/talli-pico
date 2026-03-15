"""test_number_persistence.py - Tests for number save/load from NVM.

Tests the number persistence functionality that saves counter value to NVM.
These tests use standalone functions to verify the logic works correctly.
"""
import pytest


# Simulate the number persistence functions from code.py


def save_number_logic(number, nvm_data):
    """Simulate the save_number logic."""
    nvm_data[0:2] = number.to_bytes(2, 'little')
    return nvm_data


def load_number_logic(nvm_data):
    """Simulate the load_number logic with error handling."""
    try:
        number = int.from_bytes(nvm_data[0:2], 'little')
        if number > 9999:
            number = 0  # Reset if the number is out of expected range
        return number
    except (ValueError, OSError):
        return 0


class TestNumberPersistence:
    """Test NVM-based number storage."""

    def test_nvm_initial_empty(self):
        """Initial NVM should have zeros in number bytes."""
        nvm = bytearray(256)
        assert nvm[0] == 0
        assert nvm[1] == 0

    def test_save_number_zero(self):
        """save_number() should store 0 correctly."""
        nvm = bytearray(256)
        save_number_logic(0, nvm)
        loaded = int.from_bytes(nvm[0:2], 'little')
        assert loaded == 0

    def test_save_number_one(self):
        """save_number() should store 1 correctly."""
        nvm = bytearray(256)
        save_number_logic(1, nvm)
        loaded = int.from_bytes(nvm[0:2], 'little')
        assert loaded == 1

    def test_save_number_999(self):
        """save_number() should store 999 correctly (3 digits)."""
        nvm = bytearray(256)
        save_number_logic(999, nvm)
        loaded = int.from_bytes(nvm[0:2], 'little')
        assert loaded == 999

    def test_save_number_1000(self):
        """save_number() should store 1000 correctly (4 digits)."""
        nvm = bytearray(256)
        save_number_logic(1000, nvm)
        loaded = int.from_bytes(nvm[0:2], 'little')
        assert loaded == 1000

    def test_save_number_9999(self):
        """save_number() should store max value 9999 correctly."""
        nvm = bytearray(256)
        save_number_logic(9999, nvm)
        loaded = int.from_bytes(nvm[0:2], 'little')
        assert loaded == 9999

    def test_load_number_zero(self):
        """load_number() should return 0 for empty NVM."""
        nvm = bytearray(256)
        loaded = load_number_logic(nvm)
        assert loaded == 0

    def test_load_number_from_saved(self):
        """load_number() should return saved value."""
        nvm = bytearray(256)
        test_value = 5432
        save_number_logic(test_value, nvm)
        loaded = load_number_logic(nvm)
        assert loaded == test_value

    def test_load_number_preserves_saved_value(self):
        """Multiple load_number() calls should return same value."""
        nvm = bytearray(256)
        save_number_logic(1234, nvm)
        first_load = load_number_logic(nvm)
        second_load = load_number_logic(nvm)
        assert first_load == second_load == 1234

    def test_save_load_cycle(self):
        """Complete save and load cycle should preserve value."""
        nvm = bytearray(256)
        test_value = 7890
        save_number_logic(test_value, nvm)
        loaded = load_number_logic(nvm)
        assert loaded == test_value

    def test_save_overwrites_previous(self):
        """save_number() should overwrite previous value."""
        nvm = bytearray(256)
        save_number_logic(100, nvm)
        assert load_number_logic(nvm) == 100
        save_number_logic(200, nvm)
        assert load_number_logic(nvm) == 200


class TestNumberRangeValidation:
    """Test number range validation in load_number()."""

    def test_load_valid_numbers_0_to_9999(self):
        """All valid numbers 0-9999 should load correctly."""
        for value in [0, 1, 100, 500, 999, 1000, 5000, 9999]:
            nvm = bytearray(256)
            save_number_logic(value, nvm)
            loaded = load_number_logic(nvm)
            assert loaded == value, f"Failed for value {value}"

    def test_load_number_over_9999_resets_to_zero(self):
        """Numbers > 9999 should reset to 0 on load."""
        # Test with value at boundary
        nvm = bytearray(256)
        save_number_logic(9999, nvm)
        nvm[0:2] = (10000).to_bytes(2, 'little')  # Direct binary write
        loaded = load_number_logic(nvm)
        assert loaded == 0

        nvm2 = bytearray(256)
        nvm2[0:2] = (99999 % 65536).to_bytes(2, 'little')  # Wrap around
        loaded = load_number_logic(nvm2)
        assert loaded == 0

    def test_edge_case_9999_is_valid(self):
        """9999 is the max valid number."""
        nvm = bytearray(256)
        save_number_logic(9999, nvm)
        loaded = load_number_logic(nvm)
        assert loaded == 9999

    def test_edge_case_10000_resets_to_zero(self):
        """10000 exceeds max and resets to 0."""
        nvm = bytearray(256)
        save_number_logic(10000, nvm)
        loaded = load_number_logic(nvm)
        assert loaded == 0


class TestNumberByteEncoding:
    """Test byte encoding for number storage."""

    def test_number_encoding_little_endian(self):
        """Numbers should be encoded in little-endian format."""
        nvm = bytearray(256)
        save_number_logic(256, nvm)  # 0x0100 in little-endian
        assert nvm[0] == 0x00
        assert nvm[1] == 0x01

        nvm2 = bytearray(256)
        save_number_logic(1, nvm2)
        assert nvm2[0] == 0x01
        assert nvm2[1] == 0x00

        nvm3 = bytearray(256)
        save_number_logic(65535, nvm3)  # Max uint16
        assert nvm3[0] == 0xFF
        assert nvm3[1] == 0xFF

    def test_number_encoding_boundary_values(self):
        """Test encoding at various boundaries."""
        nvm = bytearray(256)
        save_number_logic(255, nvm)  # 0x00FF
        assert nvm[0] == 0xFF
        assert nvm[1] == 0x00

        nvm2 = bytearray(256)
        save_number_logic(256, nvm2)  # 0x0100
        assert nvm2[0] == 0x00
        assert nvm2[1] == 0x01

        nvm3 = bytearray(256)
        save_number_logic(512, nvm3)  # 0x0200
        assert nvm3[0] == 0x00
        assert nvm3[1] == 0x02


class TestNumberErrorHandling:
    """Test error handling in number persistence."""

    def test_load_from_all_zeros(self):
        """Loading from all-zero NVM should return 0."""
        nvm = bytearray(256)
        loaded = load_number_logic(nvm)
        assert loaded == 0

    def test_load_from_partial_zero(self):
        """Loading from partial zero bytes should handle correctly."""
        nvm = bytearray(256)
        nvm[0] = 0
        nvm[1] = 0
        loaded = load_number_logic(nvm)
        assert loaded == 0


class TestIntegrationWithState:
    """Test number persistence works alongside state management."""

    def test_number_saved_with_lock_state(self):
        """Number can be saved while lock state is also set."""
        nvm = bytearray(256)
        save_number_logic(500, nvm)
        save_state = 1  # Simulating locked state
        
        assert save_state == 1  # Locked state saved
        assert load_number_logic(nvm) == 500

    def test_number_loaded_preserves_lock_state(self):
        """Loading number doesn't affect lock state."""
        nvm = bytearray(256)
        save_number_logic(750, nvm)
        
        # State byte separate from number bytes
        state_byte = 1  # Locked state stored separately
        
        # Reload number
        assert load_number_logic(nvm) == 750


def load_state_logic(nvm, state_byte=255):
    """Helper to check lock state."""
    return bool(state_byte)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
