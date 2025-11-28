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

### `control.py` - Smart Plug Controller

**Class: `SmartPlugController`**
- `__init__(mode='temp', temp_thresholds=(66.0, 70.0), hum_thresholds=(35.0, 45.0), schedule=(2,13))`
  - `mode`: `'temp'` or `'humidity'` selects which metric drives control
  - `temp_thresholds`: `(low, high)` Fahrenheit hysteresis pair
  - `hum_thresholds`: `(low, high)` %RH hysteresis pair
  - `schedule`: `(start_hour_utc, end_hour_utc)` active window (wraps midnight if start > end)
- `is_active_time()` → `bool`: inside scheduled hours
- `evaluate(plug, temp, hum)` → `(status_text, status_num, reason)`
  - `status_text`: `'On' | 'Off' | 'Non_heater_time'`
  - `status_num`: `1 | 0 | -1`
  - Applies hysteresis: below low → ON, above high → OFF, between → maintain
- `build_default_controller(mode='temp')`: factory convenience

### Main Application Logic (`main.py`)

Refactored for compactness. Key functions:

```python
sensor, monitor, plug, controller = setup()

def loop_once():
  ok, temp, hum = sensor.read()
  if not ok:
    return
  status_txt, status_num, reason = controller.evaluate(plug, temp, hum)
  send_blynk(temp, hum, status_txt, status_num)
```

Execution: `while True: loop_once(); sleep(30)`

Virtual pin mapping is configurable per device via `PIN_MAP` in `secret.py`:

```python
PIN_MAP = ('V10','V11','V12','V13')  # temp, humidity, status text, status numeric
```

If absent, defaults to `('V0','V1','V2','V3')`.

### Control Modes

- Temperature Mode: uses `temp_thresholds` (default 66/70°F)
- Humidity Mode: set controller with `mode='humidity'` to use `hum_thresholds` (default 35/45 %RH)

### Schedule

Stored as UTC hours (device RTC kept in UTC). Default `(2,13)` equals 20:00–07:00 Chicago (UTC-6) using wrap-around.
Outside schedule → plug forced OFF (`status_num = -1`).

### Blynk Data

Sent as dictionary built from `PIN_MAP`:
- Pin 0: temperature (°F)
- Pin 1: humidity (%)
- Pin 2: status text
- Pin 3: status numeric

Add more pins (e.g. reason string) by extending `PIN_MAP` and `send_blynk` accordingly.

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

# Optional per-device virtual pin mapping
PIN_MAP = ("V0", "V1", "V2", "V3")  # change per device; order: temp, hum, status text, status num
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

- **GPIO 2**: WiFi connection success (2 slow blinks)
- **GPIO 5**: Sensor read heartbeat (short double blink)
- **GPIO 15**: Blynk upload success (3 medium blinks)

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

## Upload Script

`upload.sh` now copies `control.py` and performs a soft reset:

```bash
./upload.sh        # uses /dev/ttyUSB0 by default
PORT=/dev/ttyUSB1 ./upload.sh
```

## License

GPL-3.0
