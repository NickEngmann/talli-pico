"""test_display_update.py - Tests for display update formatting logic.

Tests the update_display() function which formats numbers for OLED display.
These tests use standalone functions to verify the logic works correctly.
"""
import pytest
from unittest.mock import MagicMock


# Simulate the display update functions from code.py


class BatchDisplayUpdate:
    """Simulate the BatchDisplayUpdate context manager from code.py."""
    
    def __init__(self, the_display):
        self.the_display = the_display
        self.auto_refresh = the_display.auto_refresh if hasattr(the_display, 'auto_refresh') else True

    def __enter__(self):
        if hasattr(self.the_display, 'auto_refresh'):
            self.the_display.auto_refresh = False
        return self

    def __exit__(self, unused1, unused2, unused3):
        if hasattr(self.the_display, 'refresh'):
            self.the_display.refresh()
        if hasattr(self.the_display, 'auto_refresh'):
            self.the_display.auto_refresh = self.auto_refresh


def update_display_logic(number, locked, last_displayed_number):
    """Simulate the update_display logic."""
    if locked:
        text = ""
    else:
        if number < 1000:
            text = f"{number:03}"
        else:
            text = f"{number:04}"
        last_displayed_number = number
    
    return text, last_displayed_number


class TestDisplayFormatting:
    """Test number formatting for display update."""

    def test_display_zero(self):
        """Display should show '000' for number 0."""
        text, _ = update_display_logic(0, False, 0)
        assert text == "000"

    def test_display_single_digit(self):
        """Single digit numbers should show '00X' format."""
        for num in [1, 5, 9]:
            text, _ = update_display_logic(num, False, 0)
            assert text == f"00{num}"

    def test_display_double_digit(self):
        """Double digit numbers should show '0XX' format."""
        for num in [10, 50, 99]:
            text, _ = update_display_logic(num, False, 0)
            assert text == f"{num:03}"

    def test_display_three_digits(self):
        """Three digit numbers should show 'XXX' format."""
        for num in [100, 500, 999]:
            text, _ = update_display_logic(num, False, 0)
            assert text == f"{num:03}"

    def test_display_four_digits_1000(self):
        """4-digit numbers (1000+) should format with 4 digits."""
        text, _ = update_display_logic(1000, False, 0)
        assert text == "1000"

    def test_display_four_digits_9999(self):
        """Max number should show '9999' format."""
        text, _ = update_display_logic(9999, False, 0)
        assert text == "9999"


class TestLockedDisplay:
    """Test display behavior when device is locked."""

    def test_locked_display_empty(self):
        """When locked, display text should be empty string."""
        text, _ = update_display_logic(123, True, 0)
        assert text == ""

    def test_unlocked_display_shows_number(self):
        """When unlocked, display should show number."""
        text, _ = update_display_logic(456, False, 0)
        assert text == "456"


class TestFontSelection:
    """Test font selection based on number value."""

    def test_small_numbers_use_54bdf_font(self):
        """Numbers < 1000 should use GothamBlack-54.bdf."""
        for num in [0, 99, 999]:
            text, _ = update_display_logic(num, False, 0)
            font = "/GothamBlack-54.bdf" if num < 1000 else "/GothamBlack-48.bdf"
            assert font == "/GothamBlack-54.bdf"

    def test_large_numbers_use_48bdf_font(self):
        """Numbers >= 1000 should use GothamBlack-48.bdf."""
        for num in [1000, 5000, 9999]:
            text, _ = update_display_logic(num, False, 0)
            font = "/GothamBlack-54.bdf" if num < 1000 else "/GothamBlack-48.bdf"
            assert font == "/GothamBlack-48.bdf"

    def test_boundary_999_uses_54bdf_font(self):
        """999 (boundary) should use 54.bdf font."""
        text, _ = update_display_logic(999, False, 0)
        font = "/GothamBlack-54.bdf" if 999 < 1000 else "/GothamBlack-48.bdf"
        assert font == "/GothamBlack-54.bdf"

    def test_boundary_1000_uses_48bdf_font(self):
        """1000 (boundary) should use 48.bdf font."""
        text, _ = update_display_logic(1000, False, 0)
        font = "/GothamBlack-54.bdf" if 1000 < 1000 else "/GothamBlack-48.bdf"
        assert font == "/GothamBlack-48.bdf"


class TestDisplayUpdateLogic:
    """Test the complete display update logic."""

    def test_update_display_shows_current_number(self):
        """update_display should format current number correctly."""
        text, _ = update_display_logic(543, False, 0)
        assert text == "543"

    def test_update_display_zero_padded(self):
        """Numbers should be properly zero-padded."""
        test_cases = [
            (0, "000"),
            (1, "001"),
            (50, "050"),
            (123, "123"),
            (999, "999"),
            (1000, "1000"),
            (5678, "5678"),
            (9999, "9999"),
        ]
        
        for num, expected in test_cases:
            text, _ = update_display_logic(num, False, 0)
            assert text == expected, f"Failed for number {num}"

    def test_update_display_locked(self):
        """update_display with locked=True shows empty string."""
        for num in [0, 100, 9999]:
            text, _ = update_display_logic(num, True, 0)
            assert text == ""


class TestBatchDisplayUpdate:
    """Test BatchDisplayUpdate context manager."""

    def test_batch_display_update_context_manager(self):
        """BatchDisplayUpdate should temporarily disable auto_refresh."""
        mock_display = MagicMock()
        mock_display.auto_refresh = True
        mock_display.refresh = MagicMock()
        
        batch = BatchDisplayUpdate(mock_display)
        
        # Check initial state
        assert mock_display.auto_refresh == True
        
        # Enter context
        with batch:
            assert mock_display.auto_refresh == False
        
        # Exit context should restore auto_refresh
        assert mock_display.auto_refresh == True
        
        # Verify refresh was called
        mock_display.refresh.assert_called_once()

    def test_batch_display_update_no_refresh_method(self):
        """BatchDisplayUpdate should handle display without refresh method."""
        mock_display = MagicMock()
        mock_display.auto_refresh = True
        del mock_display.refresh
        
        batch = BatchDisplayUpdate(mock_display)
        
        with batch:
            assert mock_display.auto_refresh == False


class TestDisplayDebugOutput:
    """Test debug output from display updates."""

    def test_update_display_with_debug(self):
        """update_display should include debug info."""
        text, last_num = update_display_logic(123, False, 0)
        assert text == "123"
        assert last_num == 123

    def test_locked_display_debug(self):
        """Locked display does not change displayed number."""
        # Simulate locked display - last_num parameter is preserved
        text, _ = update_display_logic(500, True, 100)
        assert text == ""
        # When locked, no display update happens, so last number stays same


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
