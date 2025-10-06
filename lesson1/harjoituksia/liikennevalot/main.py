from machine import Pin, PWM
import time

# LED pins
red_led = Pin(15, Pin.OUT)
yellow_led = Pin(14, Pin.OUT)
green_led = Pin(13, Pin.OUT)

# Button pin - CHANGED to pull-up since button is between 3V3 and GP16
button = Pin(16, Pin.IN, Pin.PULL_UP)

# Buzzer pin (using PWM for sound)
buzzer = PWM(Pin(12))

# Traffic light timing intervals
RED_TIME = 2
YELLOW_TIME = 2
GREEN_TIME = 2

# Emergency duration
EMERGENCY_TIME = 5

# Button debouncing
last_button_press = 0
debounce_time = 500  # milliseconds

def all_leds_off():
    """Turn off all LEDs"""
    red_led.off()
    yellow_led.off()
    green_led.off()

def red_light():
    """Activate red light"""
    all_leds_off()
    red_led.on()

def yellow_light():
    """Activate yellow light"""
    all_leds_off()
    yellow_led.on()

def green_light():
    """Activate green light"""
    all_leds_off()
    green_led.on()

def buzzer_on(frequency=1000, duty_cycle=512):
    """Turn on buzzer with specified frequency"""
    buzzer.freq(frequency)
    buzzer.duty_u16(duty_cycle)

def buzzer_off():
    """Turn off buzzer"""
    buzzer.duty_u16(0)

def emergency_mode():
    """Handle emergency mode when button is pressed"""
    print("Emergency mode activated!")
    
    # Turn on red light and buzzer
    red_light()
    buzzer_on(1000)  # 1000 Hz frequency
    
    # Wait for emergency duration with blinking effect
    start_time = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), start_time) < EMERGENCY_TIME * 1000:
        # Make buzzer beep intermittently
        buzzer_on(1000)
        time.sleep(0.5)
        buzzer_off()
        time.sleep(0.5)
        
        # Optional: Check if button is pressed again to extend emergency
        if button.value() == 0:  # Button pressed again
            start_time = time.ticks_ms()  # Reset timer
    
    # Turn off buzzer and return to normal
    buzzer_off()
    all_leds_off()
    print("Emergency mode ended")

def check_button():
    """Check button with debouncing"""
    global last_button_press
    current_time = time.ticks_ms()
    
    if button.value() == 0:  # Button pressed (active low with pull-up)
        if time.ticks_diff(current_time, last_button_press) > debounce_time:
            last_button_press = current_time
            return True
    return False

def traffic_light_phase(duration, check_interval=0.1):
    """Run a traffic light phase with button checking"""
    start_time = time.ticks_ms()
    elapsed = 0
    
    while elapsed < duration * 1000:  # Convert to milliseconds
        if check_button():
            return True  # Button was pressed
        
        time.sleep(check_interval)
        elapsed = time.ticks_diff(time.ticks_ms(), start_time)
    
    return False  # No button press

def traffic_light_cycle():
    """One complete cycle of traffic lights with button checking"""
    # Red light
    print("Red light")
    red_light()
    if traffic_light_phase(RED_TIME):
        return True
    
    # Yellow light
    print("Yellow light")
    yellow_light()
    if traffic_light_phase(YELLOW_TIME):
        return True
    
    # Green light
    print("Green light")
    green_light()
    if traffic_light_phase(GREEN_TIME):
        return True
    
    # Yellow light again (before going back to red)
    print("Yellow light")
    yellow_light()
    if traffic_light_phase(YELLOW_TIME):
        return True
    
    return False

def main():
    """Main program loop"""
    print("Traffic Light System Started")
    print("Button test: Press the button to activate emergency mode")
    
    # Initialize all LEDs off and buzzer off
    all_leds_off()
    buzzer_off()
    
    # Test button on startup
    print("Testing button... press it now to test")
    time.sleep(2)
    if button.value() == 0:
        print("Button is working! Starting normal operation...")
    else:
        print("Button not detected. Check wiring.")
    
    while True:
        # Run normal traffic light cycle with button checking
        if traffic_light_cycle():
            emergency_mode()

# Run the program
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        # Clean up on exit
        all_leds_off()
        buzzer_off()
        print("Program stopped")