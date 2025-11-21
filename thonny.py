import network
import urequests
from machine import Pin, ADC
from time import sleep
import dht
import gc

# ==========================================
# ⚙️ CLOUD CONFIGURATION
# ==========================================
WIFI_SSID = "Arjuna"
WIFI_PASSWORD = "12345678"

# ✅ Your Specific Supabase Project URL
SUPABASE_URL = "https://nrymonqshsgsqvfmtixi.supabase.co/rest/v1/sensordata"

# 🔴 PASTE YOUR LONG 'ANON' KEY INSIDE THE QUOTES BELOW:
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5yeW1vbnFzaHNnc3F2Zm10aXhpIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjMwNDg2MjQsImV4cCI6MjA3ODYyNDYyNH0.hEjMiurbXGojZZHUe1O7IWzeUeRQuiOD4vE_MpU03ys" 

# ==========================================
# 📡 WIFI CONNECTION
# ==========================================
def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(False) # Reset interface
    sleep(1)
    wlan.active(True)
    
    if not wlan.isconnected():
        print(f"📡 Connecting to {WIFI_SSID}...")
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)
        
        timeout = 20
        while not wlan.isconnected() and timeout > 0:
            sleep(1)
            timeout -= 1
            
    if wlan.isconnected():
        print(f"✅ Connected! IP: {wlan.ifconfig()[0]}")
        return True
    else:
        print("❌ WiFi Failed")
        return False

# Connect to WiFi first
while not connect_wifi():
    print("Retrying WiFi...")
    sleep(5)

# ==========================================
# 📟 SENSOR SETUP
# ==========================================
dht_sensor = dht.DHT22(Pin(4))
mq135 = ADC(Pin(34))
mq135.atten(ADC.ATTN_11DB)

print("🔥 Warming up MQ135 (10 sec)...")
sleep(10)

# Helper Functions
def mq135_to_pm25(raw):
    # Linear approximation
    return ((raw - 0) / (4095 - 0)) * 200

def calculate_aqi_pm25(pm25):
    # Simplified calculation
    if pm25 <= 12: return round((50/12)*pm25)
    if pm25 <= 35.4: return round(((49/23.3)*(pm25-12.1)) + 51)
    if pm25 <= 55.4: return round(((49/19.9)*(pm25-35.5)) + 101)
    return 150

# ==========================================
# 🚀 MAIN LOOP
# ==========================================
while True:
    try:
        # Check WiFi Connectivity
        if not network.WLAN(network.STA_IF).isconnected():
            print("⚠️ WiFi dropped! Reconnecting...")
            connect_wifi()

        # Read Sensors
        try:
            dht_sensor.measure()
            temp = dht_sensor.temperature()
            hum = dht_sensor.humidity()
        except OSError:
            temp, hum = 0, 0

        raw_air = mq135.read()
        pm25 = mq135_to_pm25(raw_air)
        aqi = calculate_aqi_pm25(pm25)

        # 📦 Prepare Payload (Keys match Supabase Columns)
        payload = {
            "mq135": raw_air,    # Changed from 'mq135_raw' to match DB
            "temperature": temp,
            "humidity": hum,
            "aqi": aqi
        }

        print(f"☁️ Pushing to Cloud: {payload}")

        # 🔐 Headers (Required for Supabase)
        headers = {
            "apikey": SUPABASE_KEY,
            "Authorization": "Bearer " + SUPABASE_KEY,
            "Content-Type": "application/json",
            "Prefer": "return=minimal"
        }

        # Send Request
        try:
            resp = urequests.post(SUPABASE_URL, json=payload, headers=headers)
            if resp.status_code == 201:
                print("   ✅ Success! Data Saved.")
            else:
                print(f"   ❌ Error {resp.status_code}: {resp.text}")
            resp.close()
        except Exception as net_err:
            print(f"   ⚠ Network Error: {net_err}")

        gc.collect() # Clean memory
        sleep(2)

    except Exception as e:
        print(f"⚠ Sensor Loop Error: {e}")
        sleep(5)