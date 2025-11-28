"""Blynk cloud integration for sending sensor data"""
import urequests

class Monitor:
    """Blynk data sender - sends sensor data to Blynk cloud"""
    def __init__(self, auth_token):
        self.BLYNK_AUTH = auth_token
        self.BLYNK_URL = "http://blynk.cloud/external/api/batch/update"

    def send_to_blynk(self, data):
        """Send dict of virtual-pin -> value pairs to Blynk.
        Keys normalized to 'Vn' format. Returns True if successful."""
        try:
            # Normalize input to dict
            if not isinstance(data, dict):
                # Common accidental pattern: data = {..}, -> becomes a 1-tuple
                if isinstance(data, (list, tuple)) and len(data) == 1 and isinstance(data[0], dict):
                    data = data[0]
                else:
                    # Try to coerce iterable of pairs
                    try:
                        data = {k: v for k, v in data}
                    except Exception:
                        raise TypeError('send_to_blynk expected dict or iterable of (key,value); got ' + str(type(data)))
            parts = [f"token={self.BLYNK_AUTH}"]
            for k, v in data.items():
                if isinstance(k, int) or (isinstance(k, str) and k.isdigit()):
                    key = f"V{int(k)}"
                else:
                    key = str(k)
                    if not key.upper().startswith('V'):
                        key = 'V' + key
                parts.append(f"{key}={v}")
            query = '?' + '&'.join(parts)
            url = self.BLYNK_URL + query
            print('show URL:', url)
            response = urequests.get(url)
 
            try:
                success = response.status_code == 200
                print('Blynk response:', response.status_code, success)
                return success
            finally:
                response.close()
        except Exception as e:
            print('Error sending to Blynk:', e)
            return False
