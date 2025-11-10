"""Utilities for symmetric key management and payload signing.

The implementation prefers `cryptography.Fernet` if available. When the
dependency is missing, it falls back to a lightweight XOR-based cipher combined
with HMAC for integrity. The fallback is intentionally simple — projects that
necessitate stronger guarantees should install `cryptography`.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
from dataclasses import dataclass
from typing import Any, Dict, Optional


DEFAULT_KEY_BYTES = 32


class CryptoError(RuntimeError):
    """Raised when encryption/decryption/signature checks fail."""


def generate_key(length: int = DEFAULT_KEY_BYTES) -> bytes:
    """Generate a symmetric key.

    Args:
        length: key length in bytes (defaults to 32 → 256 bits).

    Returns:
        Raw bytes ready to be base64-encoded or used directly.
    """

    if length < 16:
        raise ValueError("Key length must be at least 16 bytes")
    return os.urandom(length)


def b64encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("utf-8")


def b64decode(data: str) -> bytes:
    return base64.urlsafe_b64decode(data.encode("utf-8"))


def sign_payload(payload: Dict[str, Any], secret: bytes) -> str:
    """Create a deterministic signature for a payload.

    Payload is serialized to canonical JSON (sorted keys, no spaces) before
    applying HMAC-SHA256.
    """

    serialized = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    digest = hmac.new(secret, serialized, hashlib.sha256).digest()
    return b64encode(digest)


def verify_signature(payload: Dict[str, Any], signature: str, secret: bytes) -> bool:
    expected = sign_payload(payload, secret)
    try:
        return hmac.compare_digest(expected, signature)
    except TypeError:  # pragma: no cover - guard against wrong types
        return False


def _get_fernet(key: bytes):
    try:
        from cryptography.fernet import Fernet

        if len(key) != 32:
            # Fernet expects 32 bytes urlsafe base64; normalise
            key = base64.urlsafe_b64encode(hashlib.sha256(key).digest())
        else:
            key = base64.urlsafe_b64encode(key)
        return Fernet(key)
    except ImportError:  # pragma: no cover - optional dependency
        return None


def encrypt(plaintext: str, key: bytes) -> str:
    """Encrypt text using Fernet when available, otherwise XOR + MAC.

    Returns a base64 urlsafe string with optional metadata prefix.
    """

    fernet = _get_fernet(key)
    if fernet:
        token = fernet.encrypt(plaintext.encode("utf-8"))
        return token.decode("utf-8")

    # Fallback: XOR cipher + HMAC (not strong but better than plaintext)
    key_stream = hashlib.sha256(key).digest()
    data = plaintext.encode("utf-8")
    xored = bytes(b ^ key_stream[i % len(key_stream)] for i, b in enumerate(data))
    mac = hmac.new(key, xored, hashlib.sha256).digest()
    return "xor:" + b64encode(mac + xored)


def decrypt(token: str, key: bytes) -> str:
    fernet = _get_fernet(key)
    if fernet and not token.startswith("xor:"):
        return fernet.decrypt(token.encode("utf-8")).decode("utf-8")

    if not token.startswith("xor:"):
        raise CryptoError("Unsupported token format without cryptography installed")

    payload = b64decode(token[4:])
    mac, xored = payload[:32], payload[32:]
    expected_mac = hmac.new(key, xored, hashlib.sha256).digest()
    if not hmac.compare_digest(mac, expected_mac):
        raise CryptoError("Integrity check failed (MAC mismatch)")

    key_stream = hashlib.sha256(key).digest()
    data = bytes(b ^ key_stream[i % len(key_stream)] for i, b in enumerate(xored))
    return data.decode("utf-8")


@dataclass
class SignedPayload:
    payload: Dict[str, Any]
    signature: str

    def verify(self, secret: bytes) -> bool:
        return verify_signature(self.payload, self.signature, secret)


def serialize_signed(payload: Dict[str, Any], secret: bytes) -> str:
    """Return JSON with signature embedded."""

    signature = sign_payload(payload, secret)
    wrapper = {"payload": payload, "signature": signature}
    return json.dumps(wrapper, separators=(",", ":"), sort_keys=True)


def deserialize_signed(raw: str, secret: bytes) -> SignedPayload:
    try:
        wrapper = json.loads(raw)
    except json.JSONDecodeError as exc:  # pragma: no cover - defensive
        raise CryptoError("Invalid JSON for signed payload") from exc

    payload = wrapper.get("payload")
    signature = wrapper.get("signature")
    if not isinstance(payload, dict) or not isinstance(signature, str):
        raise CryptoError("Malformed signed payload")

    signed = SignedPayload(payload=payload, signature=signature)
    if not signed.verify(secret):
        raise CryptoError("Signature verification failed")
    return signed
