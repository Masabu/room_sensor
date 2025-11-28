"""Test script for TP-Link plug connectivity"""
from wifi import connect_wifi
from tplink import TPLinkPlug
from secret import SSID1, SSID2, PASSWORD, PLUG_IP
import time

print("=" * 50)
print("TP-Link Plug Test Script")
print("=" * 50)

# Connect to WiFi
print("\n1. Connecting to WiFi...")
if connect_wifi([SSID1, SSID2], [PASSWORD, PASSWORD]):
    print("✓ WiFi connection successful")
else:
    print("✗ WiFi connection failed")
    print("Cannot proceed without WiFi")
    exit()

time.sleep(2)

# Initialize plug
print(f"\n2. Initializing TP-Link plug at {PLUG_IP}...")
plug = TPLinkPlug(PLUG_IP)

# Test 1: Get plug status
print("\n3. Testing get_status()...")
status = plug.get_status()
if status:
    print("✓ Successfully got plug status")
    print(f"Status data: {status}")
else:
    print("✗ Failed to get plug status")

time.sleep(1)

# Test 2: Turn plug ON
print("\n4. Testing turn_on()...")
if plug.turn_on():
    print("✓ Plug turned ON")
else:
    print("✗ Failed to turn plug ON")

time.sleep(2)

# Test 3: Check if plug is on
print("\n5. Testing is_on()...")
if plug.is_on():
    print("✓ Plug is ON")
else:
    print("✗ Plug is OFF or check failed")

time.sleep(2)

# Test 4: Turn plug OFF
print("\n6. Testing turn_off()...")
if plug.turn_off():
    print("✓ Plug turned OFF")
else:
    print("✗ Failed to turn plug OFF")

time.sleep(2)

# Test 5: Check if plug is off
print("\n7. Verifying plug is off...")
if not plug.is_on():
    print("✓ Plug is OFF")
else:
    print("✗ Plug is still ON")

print("\n" + "=" * 50)
print("Test completed!")
print("=" * 50)


## now try turn on and off for 5 times with 1 second interval
print("\n8. Testing rapid ON/OFF cycles...")
for i in range(5):
    print(f"\nCycle {i+1}: Turning ON...")
    if plug.turn_on():
        print("✓ Plug turned ON")
    else:
        print("✗ Failed to turn plug ON")
    
    time.sleep(1)
    
    print(f"Cycle {i+1}: Turning OFF...")
    if plug.turn_off():
        print("✓ Plug turned OFF")
    else:
        print("✗ Failed to turn plug OFF")
    
    time.sleep(1)

print("\n" + "=" * 50)
print("Rapid ON/OFF test completed!")
print("=" * 50)

