# import base64
# import os
# from typing import Optional, Tuple

# from cryptography.hazmat.backends import default_backend
# from cryptography.hazmat.primitives import hashes
# from cryptography.hazmat.primitives.ciphers.aead import AESGCM
# from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


# class SecureAudioEncryption:
#     def __init__(self, password: str, salt: Optional[bytes] = None):
#         if salt is None:
#             self.salt = os.urandom(16)
#         else:
#             self.salt = salt
#         kdf = PBKDF2HMAC(
#             algorithm=hashes.SHA256(),
#             length=32,
#             salt=self.salt,
#             iterations=100000,
#             backend=default_backend()
#         )
#         self.key = kdf.derive(password.encode())
#         self.aesgcm = AESGCM(self.key)

#     def encrypt_file(self, filepath: str) -> Tuple[bytes, bytes, bytes]:
#         """Encrypt the full file bytes and return (ciphertext, nonce, salt)."""
#         with open(filepath, "rb") as f:
#             data = f.read()
#         nonce = os.urandom(12)
#         ciphertext = self.aesgcm.encrypt(nonce, data, None)
#         return ciphertext, nonce, self.salt

#     def decrypt_to_file(self, ciphertext: bytes, nonce: bytes, output_path: str):
#         """Decrypt bytes and write to disk as output_path."""
#         plaintext = self.aesgcm.decrypt(nonce, ciphertext, None)
#         with open(output_path, "wb") as f:
#             f.write(plaintext)

#     @staticmethod
#     def encode_for_transmission(ciphertext: bytes, nonce: bytes, salt: bytes) -> str:
#         combined = (
#             len(salt).to_bytes(2, "big") + salt +
#             len(nonce).to_bytes(2, "big") + nonce +
#             ciphertext
#         )
#         return base64.b64encode(combined).decode("utf-8")

#     @staticmethod
#     def decode_from_transmission(encoded: str) -> Tuple[bytes, bytes, bytes]:
#         combined = base64.b64decode(encoded)
#         salt_len = int.from_bytes(combined[0:2], "big")
#         salt = combined[2:2+salt_len]
#         nonce_len = int.from_bytes(combined[2+salt_len:4+salt_len], "big")
#         nonce = combined[4+salt_len:4+salt_len+nonce_len]
#         ciphertext = combined[4+salt_len+nonce_len:]
#         return ciphertext, nonce, salt

import base64
import os
from typing import Optional, Tuple

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

class SecureAudioEncryption:
    """
    Client-side encryption utility. 
    Used by AudioProcessor to:
    1. Encrypt context strings before sending to AI Server.
    2. Decrypt response strings received from AI Server.
    """
    def __init__(self, password: str, salt: Optional[bytes] = None):
        if salt is None:
            self.salt = os.urandom(16)
        else:
            self.salt = salt
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=self.salt,
            iterations=100000,
            backend=default_backend()
        )
        self.key = kdf.derive(password.encode())
        self.aesgcm = AESGCM(self.key)

    def encrypt_data(self, data: bytes) -> Tuple[bytes, bytes, bytes]:
        """Encrypt raw bytes."""
        nonce = os.urandom(12)
        ciphertext = self.aesgcm.encrypt(nonce, data, None)
        return ciphertext, nonce, self.salt

    def decrypt_data(self, ciphertext: bytes, nonce: bytes, salt: bytes) -> bytes:
        """
        Decrypt raw bytes.
        """
        return self.aesgcm.decrypt(nonce, ciphertext, None)

    # --- TEXT WRAPPERS FOR LLM ---

    def encrypt_text(self, text: str) -> str:
        """
        Encrypts a string and returns a base64 encoded transmission string.
        Format: length(salt) + salt + length(nonce) + nonce + ciphertext
        """
        data = text.encode('utf-8')
        ciphertext, nonce, salt = self.encrypt_data(data)
        return self.encode_for_transmission(ciphertext, nonce, salt)

    def decrypt_text(self, encoded_transmission: str) -> str:
        """
        Decrypts a base64 encoded transmission string back to text.
        """
        ciphertext, nonce, salt = self.decode_from_transmission(encoded_transmission)
        plaintext_bytes = self.decrypt_data(ciphertext, nonce, salt)
        return plaintext_bytes.decode('utf-8')

    # --- STATIC UTILS ---

    @staticmethod
    def encode_for_transmission(ciphertext: bytes, nonce: bytes, salt: bytes) -> str:
        combined = (
            len(salt).to_bytes(2, "big") + salt +
            len(nonce).to_bytes(2, "big") + nonce +
            ciphertext
        )
        return base64.b64encode(combined).decode("utf-8")

    @staticmethod
    def decode_from_transmission(encoded: str) -> Tuple[bytes, bytes, bytes]:
        combined = base64.b64decode(encoded)
        salt_len = int.from_bytes(combined[0:2], "big")
        salt = combined[2:2+salt_len]
        nonce_len = int.from_bytes(combined[2+salt_len:4+salt_len], "big")
        nonce = combined[4+salt_len:4+salt_len+nonce_len]
        ciphertext = combined[4+salt_len+nonce_len:]
        return ciphertext, nonce, salt