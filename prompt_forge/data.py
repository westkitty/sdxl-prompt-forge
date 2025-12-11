import os
import json
from .models import VaultData
from .crypto import encrypt_vault, decrypt_vault

VAULT_FILE = "vault.enc"

def save_vault(vault: VaultData, passphrase: str, filepath: str = VAULT_FILE):
    # Dump Pydantic model to JSON string
    json_str = vault.model_dump_json()
    # Encrypt
    encrypted_bytes = encrypt_vault(json_str, passphrase)
    # Write
    with open(filepath, "wb") as f:
        f.write(encrypted_bytes)

def load_vault(passphrase: str, filepath: str = VAULT_FILE) -> VaultData:
    if not os.path.exists(filepath):
        # Return new empty vault if not found? Or raise?
        # Let's return None to indicate user needs to init
        return None
        
    with open(filepath, "rb") as f:
        data = f.read()
    
    try:
        decrypted_json = decrypt_vault(data, passphrase)
        return VaultData.model_validate_json(decrypted_json)
    except Exception as e:
        # Re-raise as a standard error for the UI to catch
        raise ValueError("Failed to decrypt vault. Wrong password or corrupted file.") from e
