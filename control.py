"""Compact controller class for smart plug (heater) based on one metric (temperature OR humidity).

Simplifications:
  * Removed combined mode – only 'temp' or 'humidity'.
  * Thresholds stored as tuples: temp_thresholds=(low, high), hum_thresholds=(low, high).
  * Schedule stored as tuple: schedule=(start_hour_utc, end_hour_utc).

SmartPlugController.evaluate(plug, temp, hum) returns:
  (status_text, status_num, reason)
    status_text: 'On' | 'Off' | 'Non_heater_time'
    status_num: 1 | 0 | -1 (non heating hours)

Hysteresis: Use low threshold to turn on, high threshold to turn off; between them maintain current state.
"""
import time

class SmartPlugController:
    def __init__(self, mode='temp', temp_thresholds=(66.0, 70.0), hum_thresholds=(35.0, 45.0), schedule=(2, 13)):
        if mode not in ('temp', 'humidity'):
            raise ValueError("mode must be 'temp' or 'humidity'")
        self.mode = mode
        self.temp_thresholds = temp_thresholds  # (low, high)
        self.hum_thresholds = hum_thresholds    # (low, high)
        self.schedule = schedule                # (start_hour_utc, end_hour_utc)

    def is_active_time(self):
        start, end = self.schedule
        hour = time.localtime()[3]
        if start > end:  # wraps midnight
            return hour >= start or hour < end
        return start <= hour < end

    def evaluate(self, plug, temp, hum):
        """Decide plug state based on configured mode.
        plug: TPLinkPlug instance
        temp: float or None (F)
        hum: float or None (%RH)
        """
        if not self.is_active_time():
            plug.turn_off()
            return 'Non_heater_time', -1, 'Outside scheduled hours'

        # Determine reading used
        if self.mode == 'temp':
            low, high = self.temp_thresholds
            reading = temp
            label = 'Temp'
        else:  # humidity mode
            low, high = self.hum_thresholds
            reading = hum
            label = 'Humidity'

        if reading is None:
            # Maintain current state if reading missing
            on = plug.is_on()
            return ('On' if on else 'Off', 1 if on else 0, f'{label} reading missing')

        # Hysteresis logic
        if reading < low:
            plug.turn_on()
            return 'On', 1, f'{label} {reading:.2f} < {low} -> ON'
        if reading > high:
            plug.turn_off()
            return 'Off', 0, f'{label} {reading:.2f} > {high} -> OFF'

        # Maintain
        on = plug.is_on()
        return ('On' if on else 'Off', 1 if on else 0, f'{label} {reading:.2f} in [{low},{high}] maintain')

# Factory for convenience (optional use in main)
def build_default_controller(mode='temp'):
    return SmartPlugController(mode=mode)
