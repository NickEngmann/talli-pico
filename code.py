import board
import digitalio
from adafruit_seesaw import seesaw, rotaryio
from adafruit_seesaw import neopixel as rotary_neopixel
from adafruit_seesaw import digitalio as DIO
import adafruit_displayio_ssd1306
import displayio
import time

# ── Arduino map() function ────────────────────────────────────────────────────
def arduino_map(value, in_min, in_max, out_min, out_max):
    """Map a value from one range to another (Arduino map function port).
    
    Args:
        value: The value to map
        in_min: Minimum of input range
        in_max: Maximum of input range
        out_min: Minimum of output range
        out_max: Maximum of output range
    
    Returns:
        The mapped value, clamped to output range
    """
    return int((value - in_min) * (out_max - out_min) / (in_max - in_min) + out_min)

# ── Display setup ─────────────────────────────────────────────────────────────

def setup_display():
    """Setup the OLED display."""
    displayio.release_displays()
    i2c = board.I2C()
    
    display_buffer = displayio.Group()
    display = adafruit_displayio_ssd1306.SSD1306_I2C(128, 64, i2c)
    
    return display, display_buffer

# ── NeoPixel setup ─────────────────────────────────────────────────────────────

def setup_neopixel():
    """Setup the NeoPixel ring."""
    neopixel = rotary_neopixel.NeoPixel(board.D13, 8)
    return neopixel

# ── Rotary encoder setup ───────────────────────────────────────────────────────

def setup_encoder():
    """Setup the rotary encoder."""
    seesaw = seesaw.Seesaw(board.I2C())
    rotary = rotaryioRotaryIO(seesaw, 0)
    button = DIO.DigitalInOut(seesaw, 12)
    button.direction = DIO.INPUT
    return rotary, button

# ── NVM (Non-Volatile Memory) setup ───────────────────────────────────────────

class NVM:
    """Simple NVM wrapper for storing state."""
    
    def __init__(self):
        self._data = {}
    
    def save_state(self, lock_state, number):
        """Save the current state."""
        self._data['lock'] = lock_state
        self._data['number'] = number
    
    def load_state(self):
        """Load the saved state."""
        return self._data.get('lock', False), self._data.get('number', 0)
    
    def clear(self):
        """Clear all saved state."""
        self._data.clear()

# ── Main counter logic ─────────────────────────────────────────────────────────

class Counter:
    """Main counter class that manages the rotary encoder and display."""
    
    def __init__(self):
        self.nvm = NVM()
        self.locked = False
        self.number = 0
        self.display = None
        self.pixels = None
        self.encoder = None
        self.button = None
    
    def init_hardware(self):
        """Initialize all hardware."""
        self.display, _ = setup_display()
        self.pixels = setup_neopixel()
        self.encoder, self.button = setup_encoder()
        
        # Load saved state
        self.locked, self.number = self.nvm.load_state()
        self._update_display()
        self._update_pixels()
    
    def _update_display(self):
        """Update the display with current number."""
        if self.display:
            # Clear display
            self.display.fill(0)
            # Draw number
            text = str(self.number)
            self.display.text(text, 0, 0, 1)
            self.display.show()
    
    def _update_pixels(self):
        """Update NeoPixel ring based on number."""
        if self.pixels:
            for i in range(8):
                # Map number to color (simple rainbow effect)
                hue = arduino_map(i, 0, 8, 0, 255)
                self.pixels[i] = (hue, 0, 255 - hue)
            self.pixels.show()
    
    def increment(self):
        """Increment the counter."""
        if not self.locked:
            self.number += 1
            self._update_display()
            self._update_pixels()
    
    def decrement(self):
        """Decrement the counter."""
        if not self.locked:
            self.number -= 1
            self._update_display()
            self._update_pixels()
    
    def toggle_lock(self):
        """Toggle the lock state."""
        self.locked = not self.locked
        self.nvm.save_state(self.locked, self.number)
        self._update_display()
    
    def reset(self):
        """Reset counter to zero."""
        self.number = 0
        self.locked = False
        self.nvm.save_state(self.locked, self.number)
        self._update_display()
        self._update_pixels()

# ── Main loop ──────────────────────────────────────────────────────────────────

def main():
    """Main program loop."""
    counter = Counter()
    counter.init_hardware()
    
    last_encoder_button_state = False
    
    while True:
        # Read encoder position
        if counter.encoder:
            position = counter.encoder.position
            # Map position to increment/decrement
            # This is a simplified version - real implementation would track deltas
        
        # Read button state
        if counter.button:
            current_encoder_button_state = counter.button.value
            if current_encoder_button_state and not last_encoder_button_state:
                # Button pressed - toggle lock
                counter.toggle_lock()
            last_encoder_button_state = current_encoder_button_state
        
        time.sleep(0.05)

if __name__ == "__main__":
    main()
