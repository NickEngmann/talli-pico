import board
import digitalio
from adafruit_seesaw import seesaw, rotaryio
from adafruit_seesaw import neopixel as rotary_neopixel
from adafruit_seesaw import digitalio as DIO
import adafruit_display_text.label
from adafruit_bitmap_font import bitmap_font
import framebufferio
import sharpdisplay
import time
import displayio
import alarm
import microcontroller
import neopixel


class BatchDisplayUpdate:
    def __init__(self, the_display):
        self.the_display = the_display
        self.auto_refresh = the_display.auto_refresh

    def __enter__(self):
        self.the_display.auto_refresh = False

    def __exit__(self, unused1, unused2, unused3):
        self.the_display.refresh()
        self.the_display.auto_refresh = self.auto_refresh


def save_state():
    global locked
    if locked:
        print("[DEBUG]Locking in Memory...")
        microcontroller.nvm[3] = 1
    else:
        print("[DEBUG]Unlocking in Memory...")
        microcontroller.nvm[3] = 0


def load_state():
    return bool(microcontroller.nvm[3])


def save_number(number):
    microcontroller.nvm[0:2] = number.to_bytes(2, 'little')


def load_number():
    try:
        number = int.from_bytes(microcontroller.nvm[0:2], 'little')
        print("[DEBUG]Number loaded from memory:", number)
        if number > 9999:
            number = 0  # Reset if the number is out of expected range
        return number
    except ValueError:
        return 0


def initialize_display():
    """Initialize and return display components."""
    displayio.release_displays()
    spi = board.SPI()
    framebuffer = sharpdisplay.SharpMemoryFramebuffer(
        spi, CS_PIN, 160, 68)
    display = framebufferio.FramebufferDisplay(framebuffer)
    
    # Load the font
    font = bitmap_font.load_font("/GothamBlack-54.bdf")
    
    # Create a Group for the text
    text_group = displayio.Group()
    
    # Create a text label
    text_area = adafruit_display_text.label.Label(font, color=0xFFFFFF)
    text_area.anchor_point = (0.5, 0.5)  # Center the text
    # Position the text in the center
    text_area.anchored_position = (
        display.width // 2, display.height // 2)
    text_group.append(text_area)
    
    return display, text_group, text_area, spi


def initialize_neopixels():
    """Initialize both onboard and encoder NeoPixels."""
    onboard_pixel = neopixel.NeoPixel(board.NEOPIXEL, 1)
    encoder_pixel = rotary_neopixel.NeoPixel(seesaw, 6, 1)
    return onboard_pixel, encoder_pixel


def set_neopixel_color(onboard_pixel, encoder_pixel, color, brightness=0.5):
    """Set NeoPixel colors with specified brightness."""
    onboard_pixel.brightness = brightness
    encoder_pixel.brightness = brightness
    onboard_pixel.fill(color)
    encoder_pixel.fill(color)
    onboard_pixel.show()
    encoder_pixel.show()


def deinit_neopixels(onboard_pixel, encoder_pixel):
    """Deinitialize NeoPixel objects."""
    onboard_pixel.deinit()
    encoder_pixel.deinit()


def update_display():
    global last_displayed_number, display, text_group, text_area, locked, number
    with BatchDisplayUpdate(display):
        if locked:
            text_area.text = ""
        else:
            if number < 1000:
                text_area.text = f"{number:03}"  # Format with 2 leading zeros
                text_area.font = bitmap_font.load_font("/GothamBlack-54.bdf")
            else:
                text_area.text = f"{number:04}"  # Format with 3 leading zeros
                text_area.font = bitmap_font.load_font("/GothamBlack-48.bdf")  # New font for numbers over 1000
            last_displayed_number = number
        display.root_group = text_group
        print("[DEBUG]Display updated. Number:", number, "Locked:", locked)


def blink_neopixels():
    """Blink both onboard and encoder NeoPixels green."""
    onboard_pixel, encoder_pixel = initialize_neopixels()
    set_neopixel_color(onboard_pixel, encoder_pixel, (0, 255, 0), brightness=1)
    time.sleep(0.25)
    set_neopixel_color(onboard_pixel, encoder_pixel, (0, 0, 0))
    deinit_neopixels(onboard_pixel, encoder_pixel)


def rotary_neopixels():
    """Show rotary encoder NeoPixels green briefly."""
    onboard_pixel, encoder_pixel = initialize_neopixels()
    set_neopixel_color(onboard_pixel, encoder_pixel, (0, 255, 0))
    time.sleep(0.15)
    set_neopixel_color(onboard_pixel, encoder_pixel, (0, 0, 0))
    deinit_neopixels(onboard_pixel, encoder_pixel)


# Configuration for CS pin (for the OLED display):
CS_PIN = board.D7
# Configuring button and encoder
BUTTON_PIN = board.D3
ENCODER_BUTTON_PIN = 24  # Pin number for the button on the rotary encoder


def initialize_hardware():
    """Initialize all hardware components."""
    global locked, number, button, last_button_state, display, text_group, text_area, spi, encoder, encoder_button, seesaw
    
    time.sleep(2)
    print("[DEBUG]Booting...")
    
    # Initialize I2C
    i2c = board.I2C()
    
    # Initialize the Seesaw (I2C rotary encoder)
    seesaw = seesaw.Seesaw(i2c, addr=0x36)
    encoder = rotaryio.IncrementalEncoder(seesaw)
    seesaw.pin_mode(24, seesaw.INPUT_PULLUP)
    encoder_button = DIO.DigitalIO(seesaw, 24)
    
    locked = load_state()
    print("[DEBUG]IS DEVICE LOCKED:" + str(locked))
    
    if not locked:
        # Variable to keep track of the number
        number = load_number()
        # Set up GPIO button
        button = digitalio.DigitalInOut(BUTTON_PIN)
        button.switch_to_input(pull=digitalio.Pull.UP)
        last_button_state = button.value
        
        # SPI and display initialization
        display, text_group, text_area, spi = initialize_display()
        
        # Display the initial number
        update_display()


def handle_button_press():
    """Handle button press events."""
    global number, last_button_state, locked
    current_button_state = button.value
    if current_button_state != last_button_state:
        if not current_button_state:
            number += 1
            if number > 9999:
                number = 0
            update_display()
            print("[DEBUG]Button pressed. Number:", number)
            blink_neopixels()  # Blink NeoPixels when the button is pressed
            save_number(number)
        last_button_state = current_button_state
        
        press_time = time.monotonic()
        while not button.value:
            if time.monotonic() - press_time > 3:
                number = 0
                locked = False
                update_display()
                save_number(number)
                print("[INFO]Button held for 3 seconds. Counter reset.")
                time.sleep(1.5)
                break
            time.sleep(0.1)  # Debounce delay


def handle_encoder_rotation():
    """Handle encoder rotation events."""
    global number, last_position, locked
    if not locked:
        # Read encoder position
        position = encoder.position
        if position != last_position:
            diff = last_position - position  # Reverse the direction
            number += diff
            number = max(0, number)  # Prevent negative numbers
            if number > 9999:
                number = 0
            update_display()
            rotary_neopixels()
            save_number(number)
            last_position = position
            print("[DEBUG]Encoder position changed. Number:", number)


def handle_encoder_button():
    """Handle encoder button press events."""
    global locked, last_encoder_button_state, display, spi, encoder, encoder_button, seesaw
    current_encoder_button_state = encoder_button.value
    if current_encoder_button_state != last_encoder_button_state:
        if last_encoder_button_state:
            locked = not locked
            update_display()
            print("[DEBUG]Encoder button pressed. Locked:", locked)
            if locked:
                displayio.release_displays()
                spi.deinit()
            save_state()
            time.sleep(1)
        last_encoder_button_state = current_encoder_button_state


def handle_locked_state():
    """Handle device in locked state."""
    global locked, number, button, last_button_state, display, text_group, text_area, spi, encoder, encoder_button, seesaw
    
    if not encoder_button.value:
        locked = False
        save_state()
        print("[INFO]Unlocked")
        
        # Variable to keep track of the number
        number = load_number()
        # Set up GPIO button
        button = digitalio.DigitalInOut(BUTTON_PIN)
        button.switch_to_input(pull=digitalio.Pull.UP)
        last_button_state = button.value
        
        # SPI and display initialization
        display, text_group, text_area, spi = initialize_display()
        
        # Display the initial number
        update_display()
    else:
        encoder = None
        encoder_button.deinit()
        seesaw.pin_mode(24, seesaw.INPUT)
        seesaw = None
        time.sleep(1)
        i2c.deinit()
        time.sleep(1)
        sleep_time = 65
        time_alarm = alarm.time.TimeAlarm(
            monotonic_time=time.monotonic() + sleep_time)
        alarm.exit_and_deep_sleep_until_alarms(time_alarm)


# Initialize hardware on startup
initialize_hardware()

last_encoder_button_state = encoder_button.value
last_position = encoder.position
last_displayed_number = 0


while True:
    if not locked:
        handle_encoder_rotation()
        handle_button_press()
    else:
        handle_locked_state()
    
    # Check for rotary encoder button press
    handle_encoder_button()
