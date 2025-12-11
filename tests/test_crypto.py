import pytest
import os
from prompt_forge.crypto import derive_key, encrypt_vault, decrypt_vault

def test_derive_key():
    salt = os.urandom(16)
    key1 = derive_key("password123", salt)
    key2 = derive_key("password123", salt)
    assert key1 == key2
    assert len(key1) == 32

def test_encrypt_decrypt():
    passphrase = "super_secret_password"
    data = '{"key": "value", "utf8": "🔥"}'
    
    encrypted = encrypt_vault(data, passphrase)
    assert encrypted != data.encode()
    
    decrypted = decrypt_vault(encrypted, passphrase)
    assert decrypted == data

def test_wrong_password():
    passphrase = "correct"
    data = "secret"
    encrypted = encrypt_vault(data, passphrase)
    
    with pytest.raises(Exception):
        decrypt_vault(encrypted, "wrong")
