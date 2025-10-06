from machine import Pin
import time

# PIR Motion Sensor pins
pir = Pin(28, Pin.IN)  # Data pin

# LED for alarm indicator (using your existing LED)
alarm_led = Pin(15, Pin.OUT)

# Optional: Buzzer for sound alarm (if connected)
# buzzer = PWM(Pin(12))

# Alarm variables
alarm_active = True
motion_detected = False
last_motion_time = 0

def trigger_alarm():
    """Trigger the burglary alarm"""
    global motion_detected, last_motion_time
    
    motion_detected = True
    last_motion_time = time.ticks_ms()
    
    print("🚨 MOTION DETECTED! Burglary alarm triggered!")
    
    # Flash LED rapidly
    for _ in range(10):
        alarm_led.on()
        time.sleep(0.2)
        alarm_led.off()
        time.sleep(0.2)
    
    # Optional: Add buzzer sound
    # buzzer_on(1000)
    # time.sleep(2)
    # buzzer_off()

def check_motion():
    """Check PIR sensor for motion"""
    global motion_detected
    
    if pir.value() == 1:  # Motion detected
        if not motion_detected:
            trigger_alarm()
    else:
        if motion_detected:
            # Motion stopped
            motion_detected = False
            print("Area clear. Alarm reset.")
            alarm_led.off()

def main():
    """Main burglary alarm program"""
    print("Burglary Alarm System Started")
    print("Monitoring for motion...")
    print("Press Ctrl+C to stop")
    
    # Initialize
    alarm_led.off()
    
    # Calibration period (PIR sensors need 30-60 seconds to warm up)
    print("Calibrating PIR sensor (30 seconds)...")
    for i in range(30, 0, -1):
        print(f"Calibrating... {i} seconds remaining")
        time.sleep(1)
    
    print("Alarm system ACTIVE - Monitoring for intruders!")
    
    try:
        while True:
            if alarm_active:
                check_motion()
            
            # Brief delay to prevent excessive polling
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\nAlarm system stopped")
        alarm_led.off()

# Run the alarm system
main()