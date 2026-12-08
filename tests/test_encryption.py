"""
Unit tests for encryption utilities

Tests the SecureAudioEncryption class that handles:
- AES-256-GCM encryption/decryption
- Password-based key derivation (PBKDF2)
- Text encryption for LLM communication
- Base64 encoding for transmission
"""

import pytest
from app.utils.encryption import SecureAudioEncryption


class TestEncryption:
    """Tests for SecureAudioEncryption class"""

    def test_encrypt_decrypt_text_roundtrip(self):
        """
        Test that encrypting then decrypting text returns original.
        """
        password = "test_password_123"
        original_text = "This is a test transcript that should be encrypted"

        # Encrypt
        enc = SecureAudioEncryption(password)
        encrypted = enc.encrypt_text(original_text)

        # Verify it's encrypted (different from original)
        assert encrypted != original_text
        assert isinstance(encrypted, str)

        # Decrypt
        dec = SecureAudioEncryption(password, enc.salt)
        decrypted = dec.decrypt_text(encrypted)

        # Verify we get back original
        assert decrypted == original_text

    def test_different_passwords_fail_decryption(self):
        """
        Test that wrong password cannot decrypt data.
        """
        from cryptography.exceptions import InvalidTag

        correct_password = "correct_password"
        wrong_password = "wrong_password"
        text = "Sensitive data"

        # Encrypt with correct password
        enc = SecureAudioEncryption(correct_password)
        encrypted = enc.encrypt_text(text)

        # Try to decrypt with wrong password
        dec_wrong = SecureAudioEncryption(wrong_password, enc.salt)

        with pytest.raises(InvalidTag):
            dec_wrong.decrypt_text(encrypted)

    def test_encrypt_data_bytes(self):
        """
        Test encryption of raw bytes (used internally).
        """
        password = "test_password"
        data = b"Raw byte data here"

        enc = SecureAudioEncryption(password)
        ciphertext, nonce, salt = enc.encrypt_data(data)

        # Verify output types
        assert isinstance(ciphertext, bytes)
        assert isinstance(nonce, bytes)
        assert isinstance(salt, bytes)
        assert len(nonce) == 12
        assert len(salt) == 16

        # Decrypt
        decrypted = enc.decrypt_data(ciphertext, nonce, salt)
        assert decrypted == data

    def test_encode_decode_transmission(self):
        """
        Test Base64 encoding/decoding for network transmission.
        """
        ciphertext = b"encrypted data"
        nonce = b"12byte_nonce"
        salt = b"16byte_salt_here"

        # Encode
        encoded = SecureAudioEncryption.encode_for_transmission(ciphertext, nonce, salt)

        assert isinstance(encoded, str)
        assert len(encoded) > 0

        # Decode
        decoded_ciphertext, decoded_nonce, decoded_salt = SecureAudioEncryption.decode_from_transmission(encoded)

        assert decoded_ciphertext == ciphertext
        assert decoded_nonce == nonce
        assert decoded_salt == salt

    def test_same_password_same_salt_produces_same_key(self):
        """
        Test that PBKDF2 is deterministic.
        """
        password = "test_password"
        salt = b"1234567890123456"

        enc1 = SecureAudioEncryption(password, salt)
        enc2 = SecureAudioEncryption(password, salt)

        assert enc1.key == enc2.key
        assert enc1.salt == enc2.salt

    def test_long_text_encryption(self):
        """
        Test encryption of longer text (simulating full transcript).
        """
        password = "password"
        long_text = "This is a very long transcript. " * 100  # ~3000 chars

        enc = SecureAudioEncryption(password)
        encrypted = enc.encrypt_text(long_text)

        dec = SecureAudioEncryption(password, enc.salt)
        decrypted = dec.decrypt_text(encrypted)

        assert decrypted == long_text
        assert len(decrypted) == len(long_text)

    def test_empty_text_encryption(self):
        """
        Test encryption of empty string (edge case).
        """
        password = "password"
        empty_text = ""

        enc = SecureAudioEncryption(password)
        encrypted = enc.encrypt_text(empty_text)

        dec = SecureAudioEncryption(password, enc.salt)
        decrypted = dec.decrypt_text(encrypted)

        assert decrypted == empty_text

    def test_special_characters_in_text(self):
        """
        Test encryption of text with special characters.
        """
        password = "password"
        special_text = "Hello! @#$%^&*() 你好 émojis 🎉🔒"

        enc = SecureAudioEncryption(password)
        encrypted = enc.encrypt_text(special_text)

        dec = SecureAudioEncryption(password, enc.salt)
        decrypted = dec.decrypt_text(encrypted)

        assert decrypted == special_text

    def test_json_encryption(self):
        """
        Test encryption of JSON strings (LLM responses).
        """
        import json

        password = "password"
        json_data = {
            "status": "SCAM",
            "severity_score": 0.95,
            "keywords": ["urgent", "bank account", "verify"],
            "reason": "High-risk indicators detected"
        }
        json_text = json.dumps(json_data)

        enc = SecureAudioEncryption(password)
        encrypted = enc.encrypt_text(json_text)

        dec = SecureAudioEncryption(password, enc.salt)
        decrypted = dec.decrypt_text(encrypted)

        assert decrypted == json_text
        # Verify we can parse it back
        parsed = json.loads(decrypted)
        assert parsed["status"] == "SCAM"
        assert parsed["severity_score"] == 0.95

    def test_multiple_encryptions_different_output(self):
        """
        Test that encrypting same text twice produces different ciphertext (due to random nonce).
        """
        password = "password"
        text = "Same text"

        enc = SecureAudioEncryption(password)
        encrypted1 = enc.encrypt_text(text)
        encrypted2 = enc.encrypt_text(text)

        # Different nonces should produce different ciphertext
        assert encrypted1 != encrypted2

        # But both should decrypt to same text
        dec = SecureAudioEncryption(password, enc.salt)
        assert dec.decrypt_text(encrypted1) == text
        assert dec.decrypt_text(encrypted2) == text
