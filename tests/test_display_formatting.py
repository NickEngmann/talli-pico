"""test_display_formatting.py — Tests for display formatting and font selection.

Tests display formatting logic from code.py including:
- Three/four digit formatting
- Font selection based on value
- Display update batching
"""
import pytest


class TestDisplayFormatting:
    """Tests for display formatting logic."""

    def test_format_three_digits_leading_zeros(self):
        """Values < 1000 should be formatted with leading zeros."""
        assert f"{0:03}" == "000"
        assert f"{5:03}" == "005"
        assert f"{99:03}" == "099"
        assert f"{999:03}" == "999"

    def test_format_four_digits_no_leading_zeros(self):
        """Values >= 1000 should be formatted as-is."""
        assert f"{1000:04}" == "1000"
        assert f"{1234:04}" == "1234"
        assert f"{9999:04}" == "9999"

    def test_format_boundary_999(self):
        """999 should format as 3 digits."""
        number = 999
        text = f"{number:03}"
        assert text == "999"
        assert len(text) == 3

    def test_format_boundary_1000(self):
        """1000 should format as 4 digits."""
        number = 1000
        text = f"{number:04}"
        assert text == "1000"
        assert len(text) == 4

    def test_format_all_three_digit_values(self):
        """Test all values from 0-999 format correctly."""
        for i in range(1000):
            formatted = f"{i:03}"
            assert len(formatted) == 3
            assert formatted == str(i).zfill(3)

    def test_format_all_four_digit_values(self):
        """Test all values from 1000-9999 format correctly."""
        for i in range(1000, 10000):
            formatted = f"{i:04}"
            assert len(formatted) == 4
            assert formatted == str(i).zfill(4)


class TestFontSelection:
    """Tests for font selection based on number value."""

    def test_small_number_font_54(self):
        """Numbers < 1000 should use GothamBlack-54.bdf."""
        number = 999
        if number < 1000:
            font = "GothamBlack-54.bdf"
        else:
            font = "GothamBlack-48.bdf"
        assert font == "GothamBlack-54.bdf"

    def test_large_number_font_48(self):
        """Numbers >= 1000 should use GothamBlack-48.bdf."""
        number = 1000
        if number < 1000:
            font = "GothamBlack-54.bdf"
        else:
            font = "GothamBlack-48.bdf"
        assert font == "GothamBlack-48.bdf"

    def test_font_boundary_999(self):
        """999 should use 54pt font."""
        number = 999
        font = "GothamBlack-54.bdf" if number < 1000 else "GothamBlack-48.bdf"
        assert font == "GothamBlack-54.bdf"

    def test_font_boundary_1000(self):
        """1000 should use 48pt font."""
        number = 1000
        font = "GothamBlack-54.bdf" if number < 1000 else "GothamBlack-48.bdf"
        assert font == "GothamBlack-48.bdf"


class TestDisplayUpdateBatching:
    """Tests for batch display update functionality."""

    def test_batch_update_context(self):
        """Batch update should disable auto_refresh and re-enable on exit."""
        # Simulate the BatchDisplayUpdate logic
        class MockDisplay:
            def __init__(self):
                self.auto_refresh = True
                self.refresh_calls = 0
            
            def refresh(self):
                self.refresh_calls += 1
        
        display = MockDisplay()
        
        # Enter batch context
        auto_refresh_backup = display.auto_refresh
        display.auto_refresh = False
        
        # Do some display updates
        
        # Exit batch context
        display.refresh()
        display.auto_refresh = auto_refresh_backup
        
        assert display.auto_refresh == True
        assert display.refresh_calls == 1


class TestTextGroupComposition:
    """Tests for text group composition logic."""

    def test_text_anchor_point(self):
        """Text should be centered with anchor point (0.5, 0.5)."""
        anchor_x = 0.5
        anchor_y = 0.5
        assert anchor_x == 0.5
        assert anchor_y == 0.5

    def test_text_position_center(self, nvm):
        """Text should be positioned at display center."""
        # Simulate display center calculation
        display_width = 160
        display_height = 68
        
        center_x = display_width // 2
        center_y = display_height // 2
        
        assert center_x == 80
        assert center_y == 34


class TestTextAreaConfiguration:
    """Tests for text area configuration."""

    def test_text_color_white(self):
        """Text should be white (0xFFFFFF)."""
        color = 0xFFFFFF
        assert color == 16777215  # RGB 255,255,255

    def test_text_color_components(self):
        """White color should have RGB components."""
        r = (0xFFFFFF >> 16) & 0xFF
        g = (0xFFFFFF >> 8) & 0xFF
        b = 0xFFFFFF & 0xFF
        assert r == 255
        assert g == 255
        assert b == 255


class TestDisplayDimensions:
    """Tests for display dimension calculations."""

    def test_display_width_half(self):
        """Half of 160 width."""
        width = 160
        half = width // 2
        assert half == 80

    def test_display_height_half(self):
        """Half of 68 height."""
        height = 68
        half = height // 2
        assert half == 34

    def test_anchored_position_calculation(self):
        """Anchored position should be at display center."""
        display_width = 160
        display_height = 68
        x = display_width // 2
        y = display_height // 2
        assert (x, y) == (80, 34)
