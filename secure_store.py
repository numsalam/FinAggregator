from typing import Tuple
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os, base64

def encrypt_token(master_key: bytes, plaintext_token: str) -> Tuple[str, str]:
    aesgcm = AESGCM(master_key)
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, plaintext_token.encode(), None)
    return base64.b64encode(nonce).decode(), base64.b64encode(ciphertext).decode()

def decrypt_token(master_key: bytes, nonce_b64: str, ciphertext_b64: str) -> str:
    aesgcm = AESGCM(master_key)
    nonce = base64.b64decode(nonce_b64)
    ciphertext = base64.b64decode(ciphertext_b64)
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    return plaintext.decode()
