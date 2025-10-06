from machine import Pin
import time
import random

# LED pin
led = Pin(15, Pin.OUT)

# Button pin
button = Pin(14, Pin.IN, Pin.PULL_UP)

# Game variables
reaction_start_time = 0
game_active = False
last_button_state = 1  # Button not pressed (pull-up)

def start_new_round():
    """Start a new reaction game round"""
    global game_active, reaction_start_time, last_button_state
    
    # Turn LED on after 2 seconds
    time.sleep(2)
    led.on()
    
    # Random time before LED turns off (1-4 seconds)
    random_delay = random.uniform(1.0, 4.0)
    time.sleep(random_delay)
    
    # Turn LED off and start measuring
    led.off()
    reaction_start_time = time.ticks_ms()
    game_active = True
    last_button_state = button.value()  # Reset button state

def main():
    """Main program"""
    global game_active, last_button_state
    
    # Initialize
    led.off()
    
    # Start first round
    start_new_round()
    
    # Keep program running with polling
    try:
        while True:
            if game_active:
                # Check button state with debouncing
                current_button_state = button.value()
                
                # Button pressed (went from high to low)
                if last_button_state == 1 and current_button_state == 0:
                    # Wait a bit for debouncing
                    time.sleep(0.05)
                    if button.value() == 0:  # Still pressed after debounce
                        reaction_end_time = time.ticks_ms()
                        reaction_time = time.ticks_diff(reaction_end_time, reaction_start_time) / 1000.0
                        
                        if reaction_time > 0.05:  # Reasonable reaction time
                            print(f"Reaction time: {reaction_time:.3f} seconds")
                        else:
                            print("False start - too fast!")
                        
                        game_active = False
                        led.off()
                        
                        # Start new round after 2 seconds
                        time.sleep(2)
                        start_new_round()
                
                last_button_state = current_button_state
            
            time.sleep(0.01)  # Small delay for polling
            
    except KeyboardInterrupt:
        led.off()
        print("Game stopped")

# Run the game
main()