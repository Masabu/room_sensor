"""Utility functions for room sensor project"""
from machine import Pin
import time

def LED(pin_num, repeattition=2, interval=0.1):
    """Blink LED on specified pin"""
    led = Pin(pin_num, Pin.OUT)
    for i in range(repeattition):
        led.on()
        time.sleep(interval)
        led.off()
        time.sleep(interval)
    # Ensure LED is off at the end
    led.off()

def sync_time_chicago(log):
    import ntptime
    try:
        ntptime.settime()  # Sets the RTC to UTC from NTP
        print("NTP time sync successful")
        log['ntp_sync'] = True
    except Exception as e:
        print("NTP sync failed:", e)
        log['ntp_sync'] = False
    # Set timezone offset for Chicago (UTC-6 or UTC-5 DST)
    # MicroPython does not handle DST, so use UTC-6 for standard time
    chicago_offset = -6 * 3600
    t = time.localtime(time.time() + chicago_offset)
    # Format: YYYY:MM-DD:HH:MM
    localtime_str = "{:04d}:{:02d}-{:02d}:{:02d}:{:02d}".format(t[0], t[1], t[2], t[3], t[4])
    log['localtime_str'] = localtime_str
    print("Local Chicago time:", localtime_str)
