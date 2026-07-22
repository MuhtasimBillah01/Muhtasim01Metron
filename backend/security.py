import os
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from dotenv import load_dotenv

try:
    import wmi
except ImportError:
    wmi = None

# Load environment variables
load_dotenv()

def get_hwid():
    """Extracts a unique Hardware ID (UUID) for the Windows machine"""
    try:
        if wmi is None:
            return "UNKNOWN_HWID_FALLBACK_12345"
        c = wmi.WMI()
        hwid = c.Win32_ComputerSystemProduct()[0].UUID
        return hwid
    except Exception as e:
        # Fallback if WMI fails
        return "UNKNOWN_HWID_FALLBACK_12345"

def generate_fernet_key(master_secret: str, salt: bytes = b'algotrader_salt'):
    """Generates a consistent Fernet key derived from the master secret and HWID"""
    hwid = get_hwid()
    # Bind HWID to the master secret
    combined_secret = f"{master_secret}_{hwid}".encode()
    
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(combined_secret))
    return Fernet(key)

def init_security():
    """Ensures .env exists and has a MASTER_SECRET"""
    if not os.path.exists(".env"):
        # Generate a random base secret
        random_secret = base64.urlsafe_b64encode(os.urandom(32)).decode('utf-8')
        with open(".env", "w") as f:
            f.write(f"MASTER_SECRET={random_secret}\n")
        os.environ["MASTER_SECRET"] = random_secret
        return random_secret
    return os.getenv("MASTER_SECRET")

# Initialize and create cipher suite
MASTER_SECRET = init_security()
if not MASTER_SECRET:
    MASTER_SECRET = init_security() # Fallback reload

cipher_suite = generate_fernet_key(MASTER_SECRET)

def encrypt_data(data: str) -> str:
    if not data:
        return data
    return cipher_suite.encrypt(data.encode()).decode()

def decrypt_data(encrypted_data: str) -> str:
    if not encrypted_data:
        return encrypted_data
    try:
        return cipher_suite.decrypt(encrypted_data.encode()).decode()
    except Exception:
        # Decryption failed (e.g., wrong HWID or altered secret)
        return None
