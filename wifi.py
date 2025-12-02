import network
import time

def connect_wifi(ssid_list, password_list, max_attempts=10, log=None):
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if log is not None:
        log['wifi'] = {}

    for ssid, password in zip(ssid_list, password_list):
        print("Trying SSID:", ssid)
        wlan.disconnect()
        wlan.connect(ssid, password)
        for attempt in range(max_attempts):
            print(f"Connection attempt {attempt + 1}")
            if wlan.isconnected():
                print("Connected to", ssid)
                print("IP:", wlan.ifconfig()[0])
                #Led_Toggle(2, "ON")
                if log is not None:
                    log['wifi']['ip'] = wlan.ifconfig()[0]
                    log['wifi']['ssid'] = ssid
                    log['wifi']['attempts'] = attempt + 1
                return True
            time.sleep(1)
        print("Failed to connect to", ssid)
    print("All SSIDs failed.")

    return False

def disconnect_wifi():
    """Deactivate WiFi STA interface to reduce power consumption (battery mode)."""
    try:
        wlan = network.WLAN(network.STA_IF)
        if wlan.active():
            wlan.disconnect()
            wlan.active(False)
            print("WiFi interface deactivated")
        else:
            print("WiFi already inactive")
    except Exception as e:
        print("WiFi deactivate error:", e)