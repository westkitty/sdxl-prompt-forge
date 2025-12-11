import os
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.argon2 import Argon2id

# Configuration for Argon2id
# These parameters should be tuned for security vs performance. 
# For an offline local app, we can afford slightly higher costs.
SALT_SIZE = 16
KEY_SIZE = 32

def derive_key(passphrase: str, salt: bytes) -> bytes:
    """Derive a 32-byte key from the passphrase using Argon2id."""
    kdf = Argon2id(
        salt=salt,
        length=KEY_SIZE,
        iterations=2, # Moderate iterations
        lanes=4,
        memory_cost=64 * 1024, # 64 MB
    )
    return kdf.derive(passphrase.encode())

def encrypt_vault(data: str, passphrase: str) -> bytes:
    """
    Encrypts the string data using a key derived from the passphrase.
    Returns bytes: salt (16 bytes) + encrypted_token
    """
    salt = os.urandom(SALT_SIZE)
    key = derive_key(passphrase, salt)
    
    # We use Fernet (AES-128-CBC + HMAC) for the encryption
    # Fernet requires a URL-safe base64-encoded 32-byte key
    fernet_key = base64.urlsafe_b64encode(key)
    f = Fernet(fernet_key)
    
    token = f.encrypt(data.encode())
    return salt + token

def decrypt_vault(data_blob: bytes, passphrase: str) -> str:
    """
    Decrypts the blob. Expects the first 16 bytes to be the salt.
    """
    if len(data_blob) < SALT_SIZE:
        raise ValueError("Invalid vault file format.")
        
    salt = data_blob[:SALT_SIZE]
    ciphertext = data_blob[SALT_SIZE:]
    
    key = derive_key(passphrase, salt)
    fernet_key = base64.urlsafe_b64encode(key)
    f = Fernet(fernet_key)
    
    return f.decrypt(ciphertext).decode()
