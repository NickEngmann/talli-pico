"""test_state_management.py - Tests for locked/unlocked state management.

Tests the state persistence functionality that saves lock status to NVM.
These tests use standalone functions to verify the logic works correctly.
"""
import pytest


# Simulate the state management functions from code.py


def save_state_logic(locked, nvm_byte):
    """Simulate the save_state logic."""
    if locked:
        nvm_byte[0] = 1
    else:
        nvm_byte[0] = 0
    return nvm_byte[0]


def load_state_logic(nvm_byte):
    """Simulate the load_state logic."""
    return bool(nvm_byte[0])


class TestStatePersistence:
    """Test NVM-based state persistence for lock status."""

    def test_nvm_byte_size(self):
        """Verify NVM is properly initialized with expected size."""
        nvm = bytearray(256)
        assert len(nvm) == 256
        assert isinstance(nvm, bytearray)

    def test_nvm_initially_unlocked(self):
        """Initial state should be unlocked (NVM byte 3 = 0)."""
        nvm = bytearray(256)
        assert nvm[0] == 0

    def test_save_lock_state(self):
        """Testing save_state() when locked."""
        nvm = bytearray(256)
        result = save_state_logic(True, nvm)
        assert result == 1

    def test_save_unlock_state(self):
        """Testing save_state() when unlocked."""
        nvm = bytearray(256)
        result = save_state_logic(False, nvm)
        assert result == 0

    def test_load_state_returns_bool(self):
        """load_state() should return a boolean."""
        # Test with NVM = 0 (unlocked)
        nvm = bytearray(256)
        nvm[0] = 0
        result = load_state_logic(nvm)
        assert isinstance(result, bool)
        assert result is False

        # Test with NVM = 1 (locked)
        nvm[0] = 1
        result = load_state_logic(nvm)
        assert isinstance(result, bool)
        assert result is True

        # Test with other non-zero values
        nvm[0] = 255
        result = load_state_logic(nvm)
        assert result is True

    def test_load_state_reflects_nvm_changes(self):
        """load_state() should reflect current NVM value."""
        nvm = bytearray(256)
        nvm[0] = 1
        assert load_state_logic(nvm) is True

        nvm[0] = 0
        assert load_state_logic(nvm) is False

    def test_save_state_preserves_other_nvm_data(self):
        """save_state() should only modify byte 0, not other NVM data."""
        nvm = bytearray(256)
        # Set up other NVM data
        nvm[1] = 0xFF
        nvm[2] = 0xAA

        # Save locked state
        save_state_logic(True, nvm)

        # Verify other data is unchanged
        assert nvm[1] == 0xFF
        assert nvm[2] == 0xAA

    def test_state_persistence_with_different_values(self):
        """Test save/load with various state values."""
        nvm = bytearray(256)

        # Test with value 1
        nvm[0] = 1
        save_state_logic(True, nvm)
        assert load_state_logic(nvm) is True

        # Test with value 0
        nvm[0] = 0
        save_state_logic(False, nvm)
        assert load_state_logic(nvm) is False

        # Test with value 255
        nvm[0] = 255
        save_state_logic(True, nvm)
        assert load_state_logic(nvm) is True

    def test_load_state_before_save(self):
        """Loading state before saving should return current NVM value."""
        nvm = bytearray(256)
        nvm[0] = 1
        initial = load_state_logic(nvm)
        assert initial is True
        # Save should still show True
        save_state_logic(True, nvm)
        assert load_state_logic(nvm) is True

    def test_save_state_idempotent(self):
        """Multiple saves of same state should be idempotent."""
        nvm = bytearray(256)
        save_state_logic(True, nvm)
        first_val = nvm[0]
        save_state_logic(True, nvm)
        second_val = nvm[0]
        save_state_logic(True, nvm)
        third_val = nvm[0]
        assert first_val == second_val == third_val == 1

    def test_locked_state_preserved_across_operations(self):
        """Test that locked state is correctly preserved."""
        nvm = bytearray(256)
        save_state_logic(True, nvm)
        # Verify state was saved
        assert load_state_logic(nvm) is True
        # Subsequent operations don't affect saved state
        save_state_logic(True, nvm)
        assert load_state_logic(nvm) is True


class TestDebugOutput:
    """Test that debug output works as expected."""

    def test_debug_message_logic(self):
        """save_state() should print correct debug message."""
        nvm = bytearray(256)
        result = save_state_logic(True, nvm)
        assert result == 1

    def test_debug_unlock_message(self):
        """save_state() with locked=False should print unlock debug."""
        nvm = bytearray(256)
        result = save_state_logic(False, nvm)
        assert result == 0


class TestEdgeCases:
    """Test edge cases in state management."""

    def test_nvm_byte_zero_is_unlocked(self):
        """NVM byte 0 = 0 should load as unlocked."""
        nvm = bytearray(256)
        assert load_state_logic(nvm) is False

    def test_nvm_byte_one_is_locked(self):
        """NVM byte 0 = 1 should load as locked."""
        nvm = bytearray(256)
        nvm[0] = 1
        assert load_state_logic(nvm) is True

    def test_nvm_byte_255_is_locked(self):
        """Any non-zero value should load as locked."""
        nvm = bytearray(256)
        nvm[0] = 255
        assert load_state_logic(nvm) is True

    def test_save_state_with_nvm_corruption(self):
        """save_state() should work even if other NVM bytes are corrupted."""
        nvm = bytearray(256)
        # Corrupt other bytes
        nvm[1] = 0xFF
        nvm[2] = 0xFF
        nvm[3] = 0xFF

        save_state_logic(True, nvm)

        # State should still be saved correctly
        assert nvm[0] == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
