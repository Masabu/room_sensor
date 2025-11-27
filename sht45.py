"""SHT45 Temperature and Humidity Sensor Driver"""
from machine import I2C
import time

'''
SHT41 VIN → ESP32 3.3V
SHT41 GND → ESP32 GND
SHT41 SCL → ESP32 GPIO 22 (default I2C clock)
SHT41 SDA → ESP32 GPIO 21 (default I2C data)
'''

class SHT45:
    """Driver for SHT45 temperature and humidity sensor"""
    
    DEFAULT_ADDR = 0x44
    CMD_MEASURE_HIGH_PRECISION = 0xFD
    
    def __init__(self, i2c, address=DEFAULT_ADDR):
        """
        Initialize SHT45 sensor
        
        Args:
            i2c: I2C bus instance
            address: I2C address (default 0x44)
        """
        self.i2c = i2c
        self.address = address
        
    def celsius_to_fahrenheit(self, celsius):
        return (celsius * 9/5) + 32

    def read(self):
        """
        Read temperature and humidity from sensor
        
        Returns:
            tuple: (success: bool, temperature in °F, humidity in %)
        """
        try:
            # Send measurement command (high precision)
            self.i2c.writeto(self.address, bytes([self.CMD_MEASURE_HIGH_PRECISION]))
            
            # Wait for measurement to complete
            time.sleep_ms(10)
            
            # Read 6 bytes (temp MSB, temp LSB, temp CRC, hum MSB, hum LSB, hum CRC)
            data = self.i2c.readfrom(self.address, 6)
            
            # Convert temperature (first 2 bytes)
            temp_raw = (data[0] << 8) | data[1]
            temperature = -45 + (175 * temp_raw / 65535)

            # convert into fahrenheit
            temperature = self.celsius_to_fahrenheit(temperature)
            
            # Convert humidity (bytes 3-4)
            hum_raw = (data[3] << 8) | data[4]
            humidity = 100 * hum_raw / 65535
            
            return True, temperature, humidity
        except Exception as e:
            print(f"SHT45 read error: {e}")
            return False, None, None
