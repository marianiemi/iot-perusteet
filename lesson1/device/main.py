import time
import network
import urequests
from machine import Pin
import dht

# --------- ASETUKSET ---------
WIFI_SSID = "YOUR_WIFI_SSID"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"

API_BASE = "http://<HOST>:3000"
POST_PATH = "/api/v1/measurements"

DEVICE_ID = "pico-001"
DHT_PIN = 15           
LED_PIN = "LED"        

READING_INTERVAL = 10  

led = Pin(LED_PIN, Pin.OUT) if LED_PIN == "LED" else Pin(int(LED_PIN), Pin.OUT)
sensor = dht.DHT22(Pin(DHT_PIN))

def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("Yhdistetään WiFiin:", WIFI_SSID)
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)
        timeout = 25
        while not wlan.isconnected() and timeout > 0:
            print(".", end="")
            time.sleep(1)
            timeout -= 1
        print()
    if wlan.isconnected():
        print("WiFi OK. IP:", wlan.ifconfig()[0])
        return True
    print("WiFi epäonnistui")
    return False

def read_dht():
    try:
        sensor.measure()
        t = sensor.temperature()   # °C
        h = sensor.humidity()      # %

        if t is None or h is None:
            return None, None
        if not (-40 <= t <= 85 and 0 <= h <= 100):
            return None, None
        return t, h
    except Exception as e:
        print("DHT virhe:", e)
        return None, None

def post_measurement(tempC, hum):
    url = API_BASE + POST_PATH
    payload = {
        "device_id": DEVICE_ID,
        "temperatureC": float(tempC),
        "humidity": float(hum),
        "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    }
    try:
        res = urequests.post(url, json=payload)
        ok = (200 <= res.status_code < 300)
        res.close()
        return ok
    except Exception as e:
        print("POST virhe:", e)
        return False

def blink(times=1, delay=0.15):
    for _ in range(times):
        led.on()
        time.sleep(delay)
        led.off()
        time.sleep(delay)

def main():
    print("IoT Weather node käynnistyy…")
    if not connect_wifi():
        print("Keskeytetään: ei WiFiä")
        return

    while True:
        t, h = read_dht()
        if t is None:
            print("Mittaus epäonnistui")
        else:
            print("Lukema: %.1f °C, %.1f %%RH" % (t, h))
            if post_measurement(t, h):
                print("Lähetetty backendille")
                blink(2)
            else:
                print("Lähetys epäonnistui")
        time.sleep(READING_INTERVAL)

main()
