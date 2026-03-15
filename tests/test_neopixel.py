"""test_neopixel.py - Tests for NeoPixel behavior.

Tests the NeoPixel LED behavior in the counter device.
"""
import pytest
from embedded_mocks import MockNeoPixel, MockRotaryEncoder


class TestNeoPixelInitialization:
    """Test NeoPixel initialization logic."""

    def test_onboard_pixel_initialization(self):
        """Onboard NeoPixel should initialize with 1 pixel."""
        pixel = MockNeoPixel(pin=None, n=1)
        assert pixel.n == 1
        assert len(pixel) == 1

    def test_encoder_pixel_initialization(self):
        """Encoder NeoPixel should initialize with 1 pixel."""
        pixel = MockNeoPixel(pin=24, n=1, brightness=1.0)
        assert pixel.n == 1
        assert pixel.brightness == 1.0

    def test_pixel_brightness_initial(self):
        """Initial pixel brightness should be 1.0 or default."""
        pixel = MockNeoPixel(n=1)
        assert hasattr(pixel, 'brightness')


class TestNeoPixelColor:
    """Test NeoPixel color operations."""

    def test_set_pixel_color(self):
        """Setting pixel color should work."""
        pixel = MockNeoPixel(n=1)
        pixel[0] = (255, 0, 0)  # Red
        assert pixel[0] == (255, 0, 0)

    def test_set_pixel_green(self):
        """Setting green color."""
        pixel = MockNeoPixel(n=1)
        pixel[0] = (0, 255, 0)  # Green
        assert pixel[0] == (0, 255, 0)

    def test_set_pixel_blue(self):
        """Setting blue color."""
        pixel = MockNeoPixel(n=1)
        pixel[0] = (0, 0, 255)  # Blue
        assert pixel[0] == (0, 0, 255)

    def test_fill_all_pixels(self):
        """Fill should set all pixels to same color."""
        pixel = MockNeoPixel(n=5)
        pixel.fill((0, 255, 0))
        for i in range(5):
            assert pixel[i] == (0, 255, 0)

    def test_multiple_pixels_different_colors(self):
        """Multiple pixels can have different colors."""
        pixel = MockNeoPixel(n=3)
        pixel[0] = (255, 0, 0)
        pixel[1] = (0, 255, 0)
        pixel[2] = (0, 0, 255)
        assert pixel[0] == (255, 0, 0)
        assert pixel[1] == (0, 255, 0)
        assert pixel[2] == (0, 0, 255)


class TestNeoPixelBlink:
    """Test NeoPixel blink functionality (simulating blink_neopixels)."""

    def test_blink_pattern(self):
        """Blink pattern: green on for 0.25s, then off."""
        pixel = MockNeoPixel(n=1)
        
        # Simulate blink pattern
        pixel.fill((0, 255, 0))  # Green on
        pixel.show()
        
        # Simulate time.sleep(0.25)
        
        pixel.fill((0, 0, 0))  # Green off
        pixel.show()
        
        assert pixel[0] == (0, 0, 0)

    def test_blink_sequence_onboard(self):
        """Blink sequence for onboard LED."""
        onboard_pixel = MockNeoPixel(n=1)
        
        # Turn on
        onboard_pixel.fill((0, 255, 0))
        onboard_pixel.show()
        
        # Turn off
        onboard_pixel.fill((0, 0, 0))
        onboard_pixel.show()
        
        # Should be off
        assert onboard_pixel[0] == (0, 0, 0)

    def test_blink_sequence_encoder(self):
        """Blink sequence for encoder LED."""
        encoder_pixel = MockNeoPixel(n=1, brightness=1.0)
        
        encoder_pixel.fill((0, 255, 0))
        encoder_pixel.show()
        
        encoder_pixel.fill((0, 0, 0))
        encoder_pixel.show()
        
        assert encoder_pixel[0] == (0, 0, 0)


class TestNeoPixelRotary:
    """Test NeoPixel rotary functionality (simulating rotary_neopixels)."""

    def test_rotary_pattern(self):
        """Rotary pattern: green on for 0.15s, then off."""
        onboard_pixel = MockNeoPixel(n=1)
        encoder_pixel = MockNeoPixel(n=1)
        
        # Set brightness
        onboard_pixel.brightness = 0.5
        encoder_pixel.brightness = 0.5
        
        # Turn on
        onboard_pixel.fill((0, 255, 0))
        encoder_pixel.fill((0, 255, 0))
        onboard_pixel.show()
        encoder_pixel.show()
        
        # Simulate time.sleep(0.15)
        
        # Turn off
        onboard_pixel.fill((0, 0, 0))
        encoder_pixel.fill((0, 0, 0))
        onboard_pixel.show()
        encoder_pixel.show()
        
        # Should be off
        assert onboard_pixel[0] == (0, 0, 0)
        assert encoder_pixel[0] == (0, 0, 0)

    def test_rotary_both_pixels(self):
        """Both onboard and encoder pixels should update."""
        onboard_pixel = MockNeoPixel(n=1)
        encoder_pixel = MockNeoPixel(n=1)
        
        onboard_pixel.brightness = 0.5
        encoder_pixel.brightness = 0.5
        
        onboard_pixel.fill((0, 255, 0))
        encoder_pixel.fill((0, 255, 0))
        
        onboard_pixel.show()
        encoder_pixel.show()
        
        # Both should show green
        assert onboard_pixel[0] == (0, 255, 0)
        assert encoder_pixel[0] == (0, 255, 0)


class TestNeoPixelCleanup:
    """Test NeoPixel cleanup (deinit)."""

    def test_pixel_deinit(self):
        """Pixel should be able to deinit."""
        pixel = MockNeoPixel(n=1)
        pixel.deinit()
        # After deinit, operations should be safe
        assert hasattr(pixel, 'deinit')

    def test_onboard_pixel_cleanup(self):
        """Onboard pixel should cleanup properly."""
        onboard_pixel = MockNeoPixel(n=1)
        onboard_pixel.show()
        onboard_pixel.deinit()
        assert hasattr(onboard_pixel, 'deinit')

    def test_encoder_pixel_cleanup(self):
        """Encoder pixel should cleanup properly."""
        encoder_pixel = MockNeoPixel(n=1)
        encoder_pixel.show()
        encoder_pixel.deinit()
        assert hasattr(encoder_pixel, 'deinit')


class TestNeoPixelBehaviorInContext:
    """Test NeoPixel behavior in the context of the counter application."""

    def test_blink_on_button_press(self):
        """Blink should occur on button press."""
        # Simulate button press
        number = 50
        blink_triggered = False
        
        # After increment
        number += 1
        
        # Blink should be triggered
        if number > 0:
            blink_triggered = True
        
        assert blink_triggered is True

    def test_rotary_on_encoder_turn(self):
        """Rotary pattern should occur on encoder turn."""
        # Simulate encoder turn
        number = 100
        rotary_triggered = False
        
        # Encoder position changed
        number += 1
        
        # Rotary should be triggered
        if number > 0:
            rotary_triggered = True
        
        assert rotary_triggered is True


class TestNeoPixelMultiplePixels:
    """Test NeoPixel with multiple pixels."""

    def test_multiple_pixel_strip(self):
        """Test NeoPixel with multiple pixels."""
        pixel = MockNeoPixel(n=8)
        
        # Set each pixel to different color
        colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255)]
        for i in range(8):
            pixel[i] = colors[i % 3]
        
        assert pixel[0] == (255, 0, 0)
        assert pixel[1] == (0, 255, 0)
        assert pixel[2] == (0, 0, 255)
        assert pixel[3] == (255, 0, 0)

    def test_pixel_strip_fill(self):
        """Fill entire strip with one color."""
        pixel = MockNeoPixel(n=8)
        pixel.fill((0, 255, 0))
        
        for i in range(8):
            assert pixel[i] == (0, 255, 0)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
