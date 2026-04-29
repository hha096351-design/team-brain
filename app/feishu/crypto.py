import hashlib
import base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend


class FeishuCrypto:
    def __init__(self, encrypt_key: str):
        self.key = hashlib.sha256(encrypt_key.encode()).digest()

    def decrypt(self, encrypted: str) -> str:
        data = base64.b64decode(encrypted)
        iv = data[:16]
        cipher = Cipher(algorithms.AES(self.key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        decrypted = decryptor.update(data[16:]) + decryptor.finalize()
        padding_len = decrypted[-1]
        return decrypted[:-padding_len].decode("utf-8")

    @staticmethod
    def verify_signature(token: str, timestamp: str, nonce: str, body: str, signature: str) -> bool:
        content = token + timestamp + nonce + body
        calculated = hashlib.sha256(content.encode()).hexdigest()
        return calculated == signature
