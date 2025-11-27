# Room Sensor with Smart Heater Control

ESP32-based temperature and humidity monitoring system with automatic heater control via TP-Link smart plug and cloud logging to Blynk.

## Features

- **Temperature & Humidity Monitoring**: SHT45 sensor with I2C communication
- **Smart Heater Control**: Automatic heater control with hysteresis and time scheduling
- **Cloud Logging**: Real-time data upload to Blynk dashboard
- **WiFi Connectivity**: Automatic connection to multiple SSIDs
- **LED Status Indicators**: Visual feedback for sensor, WiFi, and Blynk operations
- **Time Synchronization**: Automatic timezone sync to Chicago (CST/CDT)

## Hardware Requirements

- ESP32 development board
- SHT45 temperature/humidity sensor
- TP-Link Kasa smart plug
- LEDs on GPIO pins: 2, 5, 15
- I2C connections: SDA (GPIO 21), SCL (GPIO 22)

## Python Module Documentation

### `sht45.py` - SHT45 Sensor Driver

**Class: `SHT45`**
- `__init__(i2c, address=0x44)`: Initialize sensor with I2C bus
- `celsius_to_fahrenheit(celsius)`: Convert temperature to Fahrenheit
- `read()`: Read sensor and return `(success: bool, temp: float, humidity: float)`
  - Returns `(True, temp, hum)` on success
  - Returns `(False, None, None)` on error

### `wifi.py` - WiFi Connection Manager

**Functions:**
- `connect_wifi(ssids, passwords, log=print, timeout=10)`: Connect to WiFi from list of SSIDs
  - Tries each SSID/password pair until successful
  - Returns `True` if connected, `False` otherwise
- `disconnect_wifi(log=print)`: Disconnect and deactivate WiFi interface
- `get_wifi_status(log=print)`: Get current WiFi connection status

### `blynk.py` - Blynk Cloud Integration

**Class: `Monitor`**
- `__init__(auth_token)`: Initialize Blynk connection with auth token
- `send_to_blynk(data)`: Send data to Blynk virtual pins
  - `data`: Dictionary like `{'V0': 23.5, 'V1': 45.2}`
  - Keys are normalized to 'Vn' format
  - Returns `True` on HTTP 200, `False` otherwise

### `tplink.py` - TP-Link Smart Plug Control

**Functions:**
- `encrypt(string)`: Encrypt command using TP-Link protocol
- `decrypt(data)`: Decrypt response from TP-Link protocol
- `send_command(ip, command_str, timeout=5)`: Send JSON command to smart plug

**Class: `TPLinkPlug`**
- `__init__(ip)`: Initialize plug with IP address
- `get_status()`: Get plug status and system information
- `turn_on()`: Turn plug ON, returns `True` on success
- `turn_off()`: Turn plug OFF, returns `True` on success
- `is_on()`: Check if plug is currently ON

### `utilities.py` - Utility Functions

**Functions:**
- `LED(pin_num, repeattition, interval)`: Blink LED on specified GPIO pin
  - Ensures LED is OFF at completion
- `sync_time_chicago(log)`: Synchronize system time to Chicago timezone
  - Uses WorldTimeAPI
  - Updates RTC with correct time

## Main Application Logic (`main.py`)

### Initialization Sequence

1. **I2C Setup**: Initialize I2C bus on GPIO 21 (SDA) and GPIO 22 (SCL)
2. **Sensor Discovery**: Scan I2C bus for SHT45 sensor at address 0x44
3. **WiFi Connection**: Connect to available WiFi network
4. **Time Sync**: Synchronize to Chicago timezone
5. **Blynk Setup**: Initialize Blynk monitor with auth token
6. **Smart Plug Setup**: Connect to TP-Link plug via local network

### Temperature Control Logic

**Thresholds:**
- `TEMP_LOW`: 66°F (turn heater ON below this)
- `TEMP_HIGH`: 70°F (turn heater OFF above this)
- Hysteresis range: 66-70°F (maintain current state)

**Time Schedule:**
- Operating hours: 8 PM (20:00) to 7 AM (07:00)
- Outside these hours: heater is always OFF

**Control Algorithm:**
```python
if is_heater_time():
    if temp < TEMP_LOW:
        heater = ON
    elif temp > TEMP_HIGH:
        heater = OFF
    else:  # Between TEMP_LOW and TEMP_HIGH
        heater = maintain current state (hysteresis)
else:
    heater = OFF  # Non-heater time
```

### Main Loop (30 second cycle)

1. **Read Sensor**: Get temperature and humidity from SHT45
2. **LED Indicator**: Blink GPIO 5 LED (sensor read success)
3. **Heater Control**: Apply temperature control logic with time schedule
4. **Status Determination**:
   - `"On"`: Heater actively running
   - `"Off"`: Heater off (too warm or in hysteresis)
   - `"Non-heater time"`: Outside 8 PM - 7 AM schedule
5. **Blynk Upload**: Send data to virtual pins
   - V0: Temperature (°F)
   - V1: Humidity (%)
   - V2: Heater status (text)
6. **LED Indicator**: Blink GPIO 15 LED (Blynk upload success)

## Dependencies

### MicroPython Modules
- `machine`: I2C, Pin control
- `time`: Time operations and delays
- `socket`: Network communication for TP-Link
- `json`: JSON parsing for API responses
- `urequests`: HTTP requests for Blynk API

### External APIs
- **Blynk Cloud**: `http://blynk.cloud/external/api/batch/update`
- **WorldTimeAPI**: `http://worldtimeapi.org/api/timezone/America/Chicago`
- **TP-Link Local**: Port 9999 with proprietary encryption protocol

## Configuration (`secret.py`)

Create a `secret.py` file with your credentials (this file is gitignored):

```python
# WiFi credentials
SSID1 = "YourWiFiName"
SSID2 = "BackupWiFiName"
PASSWORD = "YourWiFiPassword"

# Blynk authentication
BLYNK_AUTH_TOKEN = "YourBlynkAuthToken"

# TP-Link smart plug IP
PLUG_IP = "192.168.x.x"
```

## Installation

### Flash MicroPython

```bash
# Erase flash
esptool erase-flash

# Write MicroPython firmware
esptool --baud 460800 write_flash 0x1000 ESP32_GENERIC-20250911-v1.26.1.bin
```

### Upload Files

```bash
# Upload all files to ESP32
bash upload.sh

# Or manually with mpremote
mpremote connect /dev/ttyUSB0 cp main.py :main.py
mpremote connect /dev/ttyUSB0 cp sht45.py :sht45.py
# ... etc
```

## Usage

### Normal Operation

System runs automatically on power-up:
1. Connects to WiFi
2. Syncs time
3. Monitors temperature every 30 seconds
4. Controls heater based on schedule and temperature
5. Uploads data to Blynk

### Testing TP-Link Plug

```bash
# Test plug connectivity
mpremote connect /dev/ttyUSB0 run test_plug.py
```

### Monitor Serial Output

```bash
mpremote connect /dev/ttyUSB0
```

## LED Status Indicators

- **GPIO 2**: WiFi connection success (3 slow blinks)
- **GPIO 5**: Sensor reading success (3 fast blinks)
- **GPIO 15**: Blynk upload success (5 fast blinks)

## Troubleshooting

### Sensor Not Found
- Check I2C wiring (SDA=21, SCL=22)
- Verify sensor address (should be 0x44)
- Check power supply to sensor

### WiFi Connection Failed
- Verify SSID and password in `secret.py`
- Check WiFi signal strength
- Ensure 2.4GHz network (ESP32 doesn't support 5GHz)

### TP-Link Plug Not Responding
- Verify plug IP address is correct
- Ensure plug and ESP32 are on same network
- Check plug is powered on and connected to WiFi

### Blynk Upload Failed
- Verify `BLYNK_AUTH_TOKEN` is correct
- Check internet connectivity
- Verify virtual pins are configured in Blynk dashboard

## License

GPL-3.0
