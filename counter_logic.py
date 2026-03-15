"""counter_logic.py — Pure Python counter logic extracted from hardware code.

This module contains all the business logic for the digital counter without
hardware dependencies. Import and test this logic independently from CircuitPython
hardware code.

Usage:
    from counter_logic import (
        calculate_number_change,
        wrap_number,
        clamp_number,
        format_display_text,
        select_font,
    )
"""


def wrap_number(number: int, min_val: int = 0, max_val: int = 9999) -> int:
    """Wrap a counter value within the specified range.
    
    When the value exceeds max_val, it wraps to min_val.
    When the value goes below min_val, it stays at min_val (clamped).
    
    Args:
        number: The current counter value.
        min_val: Minimum allowed value (default 0).
        max_val: Maximum allowed value before wrap (default 9999).
    
    Returns:
        The wrapped/clamped number within [min_val, max_val].
    
    Examples:
        >>> wrap_number(5)
        5
        >>> wrap_number(10000)
        0
        >>> wrap_number(9999)
        9999
        >>> wrap_number(-1)
        0
        >>> wrap_number(0)
        0
    """
    if number > max_val:
        return min_val
    return max(min_val, number)


def clamp_number(number: int, min_val: int = 0) -> int:
    """Clamp a number to the minimum value (prevent negative numbers).
    
    Args:
        number: The number to clamp.
        min_val: Minimum value (default 0).
    
    Returns:
        The clamped number, never less than min_val.
    
    Examples:
        >>> clamp_number(100)
        100
        >>> clamp_number(0)
        0
        >>> clamp_number(-5)
        0
    """
    return max(min_val, number)


def calculate_number_change(last_position: int, current_position: int) -> int:
    """Calculate the change in encoder position.
    
    Rotary encoders may wrap around 0-65535, so we calculate the difference
    accounting for the reversed rotation direction.
    
    Args:
        last_position: Previous encoder position.
        current_position: Current encoder position.
    
    Returns:
        The difference (last - current) to get correct rotation direction.
    
    Examples:
        >>> calculate_number_change(100, 95)
        5
        >>> calculate_number_change(100, 105)
        -5
        >>> calculate_number_change(0, 65535)
        -65535
    """
    return last_position - current_position


def apply_encoder_change(number: int, change: int, min_val: int = 0, max_val: int = 9999) -> int:
    """Apply encoder change to the counter value with proper wrapping.
    
    This is the core increment/decrement logic for the rotary encoder.
    
    Args:
        number: Current counter value.
        change: Encoder position change (from calculate_number_change).
        min_val: Minimum counter value.
        max_val: Maximum counter value.
    
    Returns:
        The new counter value after applying the change.
    
    Examples:
        >>> apply_encoder_change(100, 5)
        105
        >>> apply_encoder_change(100, -5)
        95
        >>> apply_encoder_change(500, 100)
        600
    """
    number += change
    number = clamp_number(number, min_val)
    number = wrap_number(number, min_val, max_val)
    return number


def format_display_text(number: int) -> tuple[str, str]:
    """Format a number for display and select appropriate font.
    
    Numbers < 1000 use 3-digit format with GothamBlack-54.bdf.
    Numbers >= 1000 use 4-digit format with GothamBlack-48.bdf.
    
    Args:
        number: The counter value to format.
    
    Returns:
        A tuple of (formatted_text, font_filename).
    
    Examples:
        >>> format_display_text(5)
        ('005', '/GothamBlack-54.bdf')
        >>> format_display_text(999)
        ('999', '/GothamBlack-54.bdf')
        >>> format_display_text(1000)
        ('1000', '/GothamBlack-48.bdf')
        >>> format_display_text(9999)
        ('9999', '/GothamBlack-48.bdf')
    """
    if number < 1000:
        text = f"{number:03}"
        font = "/GothamBlack-54.bdf"
    else:
        text = f"{number:04}"
        font = "/GothamBlack-48.bdf"
    return text, font


def calculate_display_position(display_width: int, display_height: int) -> tuple[int, int]:
    """Calculate the centered anchor position for display text.
    
    Args:
        display_width: Width of the display in pixels.
        display_height: Height of the display in pixels.
    
    Returns:
        A tuple of (center_x, center_y) for anchored_position.
    
    Examples:
        >>> calculate_display_position(160, 68)
        (80, 34)
    """
    return (display_width // 2, display_height // 2)


def get_anchor_point() -> tuple[float, float]:
    """Get the anchor point for centered text.
    
    Returns:
        Tuple of (0.5, 0.5) for center anchoring.
    
    Examples:
        >>> get_anchor_point()
        (0.5, 0.5)
    """
    return (0.5, 0.5)


def get_text_color() -> int:
    """Get the text color for display.
    
    Returns:
        White color as hex integer (0xFFFFFF).
    
    Examples:
        >>> get_text_color()
        16777215
    """
    return 0xFFFFFF


def increment_counter(number: int, max_val: int = 9999) -> int:
    """Increment a counter with wrap-around at max_val.
    
    Args:
        number: Current counter value.
        max_val: Maximum value before wrapping to 0.
    
    Returns:
        The incremented value, or 0 if it exceeded max_val.
    
    Examples:
        >>> increment_counter(5)
        6
        >>> increment_counter(9999)
        0
        >>> increment_counter(0)
        1
    """
    number += 1
    if number > max_val:
        number = 0
    return number


def decrement_counter(number: int, min_val: int = 0) -> int:
    """Decrement a counter, clamping at min_val.
    
    Args:
        number: Current counter value.
        min_val: Minimum value (cannot go below this).
    
    Returns:
        The decremented value, clamped at min_val.
    
    Examples:
        >>> decrement_counter(10)
        9
        >>> decrement_counter(0)
        0
        >>> decrement_counter(1)
        0
    """
    number -= 1
    return max(min_val, number)


def reset_counter() -> int:
    """Reset counter to zero.
    
    Returns:
        Always returns 0.
    
    Examples:
        >>> reset_counter()
        0
    """
    return 0
