from machine import I2C, Pin
import time
from sht45 import SHT45
from secret import BLYNK_AUTH_TOKEN, SSID2, PASSWORD, SSID1, PLUG_IP
from wifi import connect_wifi
from blynk import Monitor
from utilities import LED, sync_time_chicago
from tplink import TPLinkPlug

# Initialize I2C
i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=100000)

# Scan for devices
devices = i2c.scan()
print("I2C devices found:", [hex(device) for device in devices])

# Initialize SHT45 sensor
sensor = SHT45(i2c)

# Connect to WiFi
print("Connecting to WiFi...")
if connect_wifi([SSID1, SSID2], [PASSWORD, PASSWORD]):
    print("WiFi connection successful")
    LED(pin_num=2, repeattition=3, interval=1)
else:
    print("WiFi connection failed")

time.sleep(2)

log = {}

sync_time_chicago(log)


# Initialize Blynk monitor
monitor = Monitor(BLYNK_AUTH_TOKEN)

# Initialize TP-Link plug
plug = TPLinkPlug(PLUG_IP)

# Temperature thresholds for heater control (in Fahrenheit)
TEMP_LOW = 66.0   # Turn heater ON below this
TEMP_HIGH = 70.0  # Turn heater OFF above this

# Time schedule for heater (only operate during these hours)
HEATER_START_HOUR = 20  # 8 PM (20:00)
HEATER_END_HOUR = 7     # 7 AM (07:00)

def is_heater_time():
    """Check if current time is within heater operation hours (8 PM to 7 AM)"""
    current_time = time.localtime()
    current_hour = current_time[3]  # Hour in 24-hour format
    
    # If start hour > end hour, we cross midnight
    if HEATER_START_HOUR > HEATER_END_HOUR:
        # Operating hours span midnight (e.g., 20:00 to 07:00)
        return current_hour >= HEATER_START_HOUR or current_hour < HEATER_END_HOUR
    else:
        # Operating hours within same day
        return HEATER_START_HOUR <= current_hour < HEATER_END_HOUR

# Main loop
while True:
    try:
        sensor_ok, temp, hum = sensor.read()
        
        if sensor_ok:
            print(f"Temperature: {temp:.2f}°F, Humidity: {hum:.2f}%")
            LED(pin_num=5, repeattition=3, interval=0.2)
            
            # Determine heater status
            heater_status = "Unknown"
            
            # Check if we're in heater operating hours
            if is_heater_time():
                # Control heater based on temperature with hysteresis
                if temp < TEMP_LOW:
                    plug.turn_on()  # Turn heater on when too cold
                    heater_status = "On"
                    print(f"Temperature {temp:.2f}°F < {TEMP_LOW}°F - Heater ON")
                elif temp > TEMP_HIGH:
                    plug.turn_off()  # Turn heater off when warm enough
                    heater_status = "Off"
                    print(f"Temperature {temp:.2f}°F > {TEMP_HIGH}°F - Heater OFF")
                else:
                    # Between TEMP_LOW and TEMP_HIGH: maintain current state (hysteresis)
                    # Check current plug state
                    if plug.is_on():
                        heater_status = "On"
                    else:
                        heater_status = "Off"
                    print(f"Temperature {temp:.2f}°F in range [{TEMP_LOW}°F - {TEMP_HIGH}°F] - Maintaining state: {heater_status}")
            else:
                # Outside operating hours - turn heater off
                plug.turn_off()
                heater_status = "Non-heater time"
                current_time = time.localtime()
                print(f"Outside heater hours (current: {current_time[3]:02d}:00, allowed: {HEATER_START_HOUR:02d}:00-{HEATER_END_HOUR:02d}:00) - Heater OFF")
            
            # Send to Blynk: V0 = temperature, V1 = humidity, V2 = heater status
            data = {'V0': temp, 'V1': hum, 'V2': heater_status}
            blynk_ok = monitor.send_to_blynk(data)
            print("Data sent to Blynk:", blynk_ok)
            if blynk_ok:
                print("Data sent to Blynk successfully")
                LED(pin_num=15, repeattition=5, interval=0.2)
        else:
            print("Sensor read failed")
        
    except Exception as e:
        sensor_ok = False
        print(f"Error: {e}")
    
    
    time.sleep(30)
