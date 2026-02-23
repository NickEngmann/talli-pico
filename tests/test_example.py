"""test_example.py — Starter template for CircuitPython project tests.

This file shows the correct pattern for testing CircuitPython code.
EXTEND this file with more tests or create additional test_*.py files.
DO NOT modify conftest.py — it has all hardware mocks pre-configured.
"""
import pytest
from embedded_mocks import MockNeoPixel, MockI2C, MockUART, arduino_map


# Example: test a function re-implemented from the CircuitPython source
def test_map_sensor_range():
    """Test that sensor value mapping works correctly."""
    # Re-implement the mapping logic from the source code
    raw = 512  # Midpoint of 10-bit ADC
    mapped = arduino_map(raw, 0, 1023, 0, 255)
    assert mapped == 127


def test_neopixel_color_setting():
    """Test NeoPixel color assignment."""
    pixels = MockNeoPixel(n=8)
    pixels[0] = (255, 0, 0)  # Red
    pixels[1] = (0, 255, 0)  # Green
    assert pixels[0] == (255, 0, 0)
    assert pixels[1] == (0, 255, 0)
    pixels.fill((0, 0, 255))  # All blue
    assert pixels[3] == (0, 0, 255)


# NOTE: To test functions from the main source code, use the source_module fixture:
# def test_some_function(source_module):
#     result = source_module.some_function(args)
#     assert result == expected
