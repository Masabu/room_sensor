"""Entry point for room sensor. Compact version.
Features: sensor read, smart plug control (temp or humidity), Blynk upload.
Configure per-device virtual pins via PIN_MAP in secret.py (optional)."""
from machine import I2C, Pin
import time
from sht45 import SHT45
from secret import BLYNK_AUTH_TOKEN, SSID2, PASSWORD, SSID1, PLUG_IP
from wifi import connect_wifi
from blynk import Monitor
from utilities import LED, sync_time_chicago
from tplink import TPLinkPlug
from control import build_default_controller, SmartPlugController

try:
    from secret import PIN_MAP  # ('V0','V1','V2','V3') per device
except Exception:
    PIN_MAP = ('V0','V1','V2','V3')

def setup():
    i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=100000)
    sensor = SHT45(i2c)
    print("Connecting WiFi...")
    if connect_wifi([SSID1, SSID2], [PASSWORD, PASSWORD]):
        LED(pin_num=2, repeattition=2, interval=.2)
    else:
        print("WiFi failed")
    sync_time_chicago({})
    monitor = Monitor(BLYNK_AUTH_TOKEN)
    plug = TPLinkPlug(PLUG_IP)
    controller = build_default_controller(mode='temp')  # change to 'humidity' if desired
    return sensor, monitor, plug, controller

sensor, monitor, plug, controller = setup()

def send_blynk(temp, hum, status_txt, status_num):
    pins = PIN_MAP if len(PIN_MAP) >= 4 else ('V0','V1','V2','V3')
    data = {pins[0]: temp, pins[1]: hum, pins[2]: status_txt, pins[3]: status_num}
    ok = monitor.send_to_blynk(data)
    if ok:
        LED(pin_num=15, repeattition=3, interval=0.2)
    return ok

def loop_once():
    ok, temp, hum = sensor.read()
    if not ok:
        print("Sensor read failed")
        return
    print(f"Temp {temp:.2f}F Hum {hum:.2f}% Mode {controller.mode}")
    status_txt, status_num, reason = controller.evaluate(plug, temp, hum)
    print("Control:", reason)
    send_blynk(temp, hum, status_txt, status_num)
    LED(pin_num=5, repeattition=3, interval=0.2)

while True:
    try:
        loop_once()
    except Exception as e:
        print("Loop error:", e)
    time.sleep(30)
