"""TP-Link Smart Plug Control Module"""
import socket
import json

def encrypt(string):
    """Encrypt command for TP-Link protocol"""
    key = 171
    result = []
    for char in string:
        a = key ^ ord(char)
        key = a
        result.append(a)
    
    # Pack the length as 4-byte big-endian header
    data = bytes(result)
    length = len(data)
    header = bytes([
        (length >> 24) & 0xFF,
        (length >> 16) & 0xFF,
        (length >> 8) & 0xFF,
        length & 0xFF
    ])
    return header + data


def decrypt(data):
    """Decrypt response from TP-Link protocol"""
    if len(data) <= 4:
        print(f"Data too short: {len(data)} bytes")
        return ""
    
    key = 171
    result = []
    for byte in data[4:]:  # Skip 4 byte header
        result.append(key ^ byte)
        key = byte
    
    decrypted = bytes(result)
    try:
        return decrypted.decode('utf-8')
    except:
        return decrypted.decode('utf-8', errors='ignore')
    

def send_command(ip, command_str, timeout=5):
    """Send command to TP-Link smart plug"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect((ip, 9999))
        
        print(f"Sending: {command_str}")
        encrypted = encrypt(command_str)
        print(f"Encrypted: {encrypted.hex()}")
        print(f"Encrypted length: {len(encrypted)}")
        
        sock.send(encrypted)
        
        # Try to receive data
        data = b''
        while True:
            chunk = sock.recv(1024)
            if not chunk:
                break
            data += chunk
            if len(chunk) < 1024:
                break
        
        print(f"Received {len(data)} bytes")
        if len(data) > 0:
            print(f"Raw data: {data.hex()}")
        
        sock.close()
        
        if len(data) == 0:
            print("No data received from plug!")
            return None
        
        decrypted = decrypt(data)
        print(f"Decrypted: {decrypted}")
        
        return json.loads(decrypted)
            
    except Exception as e:
        print(f"TP-Link command error: {e}")
        import sys
        sys.print_exception(e)
        return None
    

    
class TPLinkPlug:
    """TP-Link Smart Plug Controller"""
    
    def __init__(self, ip):
        self.ip = ip
    
    def get_status(self):
        """Get plug status and information"""
        command_str = '{"system":{"get_sysinfo":{}}}'
        return send_command(self.ip, command_str)
    
    def turn_on(self):
        """Turn plug ON"""
        command_str = '{"system":{"set_relay_state":{"state":1}}}'
        result = send_command(self.ip, command_str)
        if result:
            print(f"Plug {self.ip} turned ON")
            return True
        return False
    
    def turn_off(self):
        """Turn plug OFF"""
        command_str = '{"system":{"set_relay_state":{"state":0}}}'
        result = send_command(self.ip, command_str)
        if result:
            print(f"Plug {self.ip} turned OFF")
            return True
        return False
    
    def is_on(self):
        """Check if plug is currently ON"""
        status = self.get_status()
        if status and 'system' in status and 'get_sysinfo' in status['system']:
            return status['system']['get_sysinfo'].get('relay_state', 0) == 1
        return False
