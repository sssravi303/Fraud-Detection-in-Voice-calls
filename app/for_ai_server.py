import base64
import os
from typing import Tuple

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# =============================================================================
# SERVER SIDE DECRYPTOR (Receives Input)
# =============================================================================


class AudioDecryptor:
    """
    Used by the AI Server to DECRYPT incoming context/transcriptions.
    """

    def __init__(self, password: str, salt: bytes):
        """
        Initialize decryptor with password and salt.
        Salt is usually extracted from the first incoming message
        or established during handshake.
        """
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend(),
        )
        self.key = kdf.derive(password.encode())
        self.aesgcm = AESGCM(self.key)

    def decrypt_bytes(self, ciphertext: bytes, nonce: bytes) -> bytes:
        return self.aesgcm.decrypt(nonce, ciphertext, None)

    def decrypt_transmission_to_text(self, encoded_transmission: str) -> str:
        """
        Takes the base64 string, decodes components, decrypts, returns string.
        Note: The class instance must have been init with the correct Salt
        found in this transmission (or previously agreed).
        """
        # Decode base64 components
        combined = base64.b64decode(encoded_transmission)

        # Helper to parse (repeating logic for standalone safety)
        salt_len = int.from_bytes(combined[0:2], "big")
        # salt = combined[2:2+salt_len] # Salt in message

        nonce_len = int.from_bytes(combined[2 + salt_len : 4 + salt_len], "big")
        nonce = combined[4 + salt_len : 4 + salt_len + nonce_len]
        ciphertext = combined[4 + salt_len + nonce_len :]

        plaintext = self.decrypt_bytes(ciphertext, nonce)
        return plaintext.decode("utf-8")

    @staticmethod
    def extract_salt_from_transmission(encoded: str) -> bytes:
        """Helper to get salt before initializing the class."""
        combined = base64.b64decode(encoded)
        salt_len = int.from_bytes(combined[0:2], "big")
        return combined[2 : 2 + salt_len]


# =============================================================================
# SERVER SIDE ENCRYPTOR (Sends Output)
# =============================================================================


class ServerEncryptor:
    """
    Used by the AI Server to ENCRYPT the LLM response/score
    before sending it back to the client.
    """

    def __init__(self, password: str, salt: bytes):
        # We reuse the same salt/key derived from the session for symmetry
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend(),
        )
        self.key = kdf.derive(password.encode())
        self.aesgcm = AESGCM(self.key)
        self.salt = salt

    def encrypt_text_response(self, text: str) -> str:
        """
        Encrypts the LLM JSON response and packages it into base64.
        """
        data = text.encode("utf-8")
        nonce = os.urandom(12)
        ciphertext = self.aesgcm.encrypt(nonce, data, None)

        # Package: len(salt) + salt + len(nonce) + nonce + ciphertext
        combined = (
            len(self.salt).to_bytes(2, "big")
            + self.salt
            + len(nonce).to_bytes(2, "big")
            + nonce
            + ciphertext
        )
        return base64.b64encode(combined).decode("utf-8")
