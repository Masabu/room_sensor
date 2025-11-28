#!/usr/bin/env bash

# Upload all required files to the device
for f in main.py sht45.py wifi.py secret.py blynk.py utilities.py tplink.py test_plug.py control.py ; do
	if [ -f "$f" ]; then
		mpremote connect /dev/ttyUSB0 cp "$f" ":$f"
	else
		echo "Skipping missing file: $f" >&2
	fi
done

mpremote connect /dev/ttyUSB0 reset

mpremote connect /dev/ttyUSB0