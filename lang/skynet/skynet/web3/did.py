"""
Skynet Web3 DID module.

Supports did:key and did:web verification and generation for testing purposes only.
No real-world identity issuance. Test keys are ephemeral.
"""

import base64
import hashlib
import re
from typing import Optional, Tuple


def _b58_encode(data: bytes) -> str:
    """Base58 encode bytes (Bitcoin alphabet)."""
    alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    num = int.from_bytes(data, byteorder="big")
    encoded = ""
    while num > 0:
        num, idx = divmod(num, 58)
        encoded = alphabet[idx] + encoded
    # Preserve leading zeros
    for byte in data:
        if byte == 0:
            encoded = "1" + encoded
        else:
            break
    return encoded or "1"


def _b58_decode(s: str) -> bytes:
    """Base58 decode string to bytes."""
    alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    num = 0
    for char in s:
        if char not in alphabet:
            raise ValueError(f"Invalid base58 character: {char}")
        num = num * 58 + alphabet.index(char)
    # Convert to bytes
    byte_length = (num.bit_length() + 7) // 8
    data = num.to_bytes(byte_length, byteorder="big")
    # Add leading zeros
    leading_zeros = 0
    for char in s:
        if char == "1":
            leading_zeros += 1
        else:
            break
    return b"\x00" * leading_zeros + data


def generate_did_key(seed: Optional[bytes] = None) -> Tuple[str, bytes]:
    """
    Generate an ephemeral did:key for testing.
    
    Args:
        seed: Optional 32-byte seed for deterministic generation (for tests).
              If None, uses os.urandom.
    
    Returns:
        Tuple of (did_string, public_key_bytes)
    """
    import os
    
    if seed is None:
        seed = os.urandom(32)
    
    if len(seed) != 32:
        raise ValueError("Seed must be 32 bytes")
    
    # For simplicity, we use the seed as the public key material directly
    # In a real implementation, this would be an Ed25519 public key
    public_key = seed
    
    # did:key format: did:key:z<base58btc-pubkey>
    # The 'z' prefix indicates base58btc encoding
    encoded_key = _b58_encode(public_key)
    did = f"did:key:z{encoded_key}"
    
    return did, public_key


def verify_did_key(did: str, public_key: bytes) -> bool:
    """
    Verify that a did:key matches the given public key.
    
    Args:
        did: The did:key string to verify
        public_key: The expected public key bytes
    
    Returns:
        True if the DID matches the public key, False otherwise
    """
    if not did.startswith("did:key:z"):
        return False
    
    encoded_part = did[len("did:key:z"):]
    try:
        decoded_key = _b58_decode(encoded_part)
    except (ValueError, IndexError):
        return False
    
    return decoded_key == public_key


def generate_did_web(domain: str, path: str = "") -> str:
    """
    Generate a did:web for testing.
    
    Args:
        domain: The domain name (e.g., "example.com")
        path: Optional path component (e.g., "alice")
    
    Returns:
        The did:web string
    """
    if not domain or not re.match(r"^[a-zA-Z0-9.-]+$", domain):
        raise ValueError("Invalid domain name")
    
    if path and not re.match(r"^[a-zA-Z0-9._-]+$", path):
        raise ValueError("Invalid path component")
    
    if path:
        return f"did:web:{domain}:{path}"
    return f"did:web:{domain}"


def verify_did_web(did: str, domain: str, path: str = "") -> bool:
    """
    Verify that a did:web matches the given domain and path.
    
    Args:
        did: The did:web string to verify
        domain: The expected domain
        path: The expected path (empty string if none)
    
    Returns:
        True if the DID matches, False otherwise
    """
    if not did.startswith("did:web:"):
        return False
    
    parts = did.split(":")
    if len(parts) < 3:
        return False
    
    did_domain = parts[2]
    did_path = parts[3] if len(parts) > 3 else ""
    
    return did_domain == domain and did_path == path
