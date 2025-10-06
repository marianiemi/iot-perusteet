from machine import Pin
import time
import dht

# DHT22 Sensor setup
dht_sensor = dht.DHT22(Pin(15))

# Measurement variables
measurement_interval = 5  # seconds between measurements
temperature = 0
humidity = 0

def read_sensor():
    """Read temperature and humidity from DHT22"""
    global temperature, humidity
    
    try:
        dht_sensor.measure()
        temperature = dht_sensor.temperature()
        humidity = dht_sensor.humidity()
        return True
    except OSError as e:
        print(f"Error reading sensor: {e}")
        return False

def display_weather():
    """Display current weather conditions"""
    print("\n" + "="*30)
    print("WEATHER STATION")
    print("="*30)
    print(f"Temperature: {temperature:.1f}°C")
    print(f"Humidity: {humidity:.1f}%")
    
    # Temperature interpretation
    if temperature < 0:
        temp_status = "Freezing ❄️"
    elif temperature < 10:
        temp_status = "Cold 🥶"
    elif temperature < 20:
        temp_status = "Cool 😊"
    elif temperature < 30:
        temp_status = "Warm ☀️"
    else:
        temp_status = "Hot 🔥"
    
    # Humidity interpretation
    if humidity < 30:
        hum_status = "Dry 🌵"
    elif humidity < 60:
        hum_status = "Comfortable 😊"
    else:
        hum_status = "Humid 💧"
    
    print(f"Condition: {temp_status}, {hum_status}")
    print("="*30)

def main():
    """Main weather station program"""
    print("Weather Station Starting...")
    print("DHT22 Sensor Initializing...")
    
    # Initial sensor reading test
    if read_sensor():
        print("Sensor initialized successfully!")
    else:
        print("Sensor initialization failed! Check wiring.")
        return
    
    time.sleep(2)
    
    reading_count = 0
    
    try:
        while True:
            reading_count += 1
            
            print(f"\nReading #{reading_count} - {time.localtime()}")
            
            if read_sensor():
                display_weather()
            else:
                print("Failed to read sensor data")
            
            # Wait before next reading
            print(f"Next update in {measurement_interval} seconds...")
            time.sleep(measurement_interval)
            
    except KeyboardInterrupt:
        print("\nWeather station stopped")

# Run the weather station
main()