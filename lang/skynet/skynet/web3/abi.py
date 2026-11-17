"""
Minimal ABI encoding/decoding for a subset of Solidity types.

Supported types:
- address (20 bytes)
- uint256 (32 bytes)
- bytes32 (32 bytes)
- string (dynamic)
- bytes (dynamic)

This module is pure Python, standard library only.
"""

import struct


def encode_address(addr: str) -> bytes:
    """Encode a hex address string (with or without 0x prefix) to 20 bytes."""
    if addr.startswith("0x") or addr.startswith("0X"):
        addr = addr[2:]
    if len(addr) != 40:
        raise ValueError(f"Address must be 40 hex chars, got {len(addr)}")
    try:
        return bytes.fromhex(addr)
    except ValueError:
        raise ValueError(f"Invalid hex address: {addr}")


def decode_address(data: bytes) -> str:
    """Decode 20 bytes to a hex address string with 0x prefix."""
    if len(data) != 20:
        raise ValueError(f"Address must be 20 bytes, got {len(data)}")
    return "0x" + data.hex()


def encode_uint256(value: int) -> bytes:
    """Encode an integer to 32 bytes big-endian."""
    if value < 0:
        raise ValueError("uint256 cannot be negative")
    if value >= (1 << 256):
        raise ValueError("uint256 overflow")
    return value.to_bytes(32, byteorder="big")


def decode_uint256(data: bytes) -> int:
    """Decode 32 bytes big-endian to an integer."""
    if len(data) != 32:
        raise ValueError(f"uint256 must be 32 bytes, got {len(data)}")
    return int.from_bytes(data, byteorder="big")


def encode_bytes32(data: bytes) -> bytes:
    """Encode exactly 32 bytes."""
    if len(data) != 32:
        raise ValueError(f"bytes32 must be 32 bytes, got {len(data)}")
    return data


def decode_bytes32(data: bytes) -> bytes:
    """Decode exactly 32 bytes."""
    if len(data) != 32:
        raise ValueError(f"bytes32 must be 32 bytes, got {len(data)}")
    return data


def encode_string(s: str) -> bytes:
    """
    Encode a string for ABI:
    - 32-byte length
    - padded data to multiple of 32
    """
    encoded = s.encode("utf-8")
    length = len(encoded)
    # Pad to multiple of 32
    padded_len = ((length + 31) // 32) * 32
    padded = encoded + b"\x00" * (padded_len - length)
    return length.to_bytes(32, byteorder="big") + padded


def decode_string(data: bytes) -> str:
    """
    Decode a string from ABI:
    - First 32 bytes are length
    - Rest is padded data
    """
    if len(data) < 32:
        raise ValueError("String data too short")
    length = int.from_bytes(data[:32], byteorder="big")
    if len(data) < 32 + length:
        raise ValueError("String data truncated")
    return data[32:32 + length].decode("utf-8")


def encode_bytes(data: bytes) -> bytes:
    """
    Encode dynamic bytes for ABI:
    - 32-byte length
    - padded data to multiple of 32
    """
    length = len(data)
    padded_len = ((length + 31) // 32) * 32
    padded = data + b"\x00" * (padded_len - length)
    return length.to_bytes(32, byteorder="big") + padded


def decode_bytes(data: bytes) -> bytes:
    """
    Decode dynamic bytes from ABI:
    - First 32 bytes are length
    - Rest is padded data
    """
    if len(data) < 32:
        raise ValueError("Bytes data too short")
    length = int.from_bytes(data[:32], byteorder="big")
    if len(data) < 32 + length:
        raise ValueError("Bytes data truncated")
    return data[32:32 + length]


def encode(types: list, values: list) -> bytes:
    """
    Encode a list of values according to their types.
    
    types: list of type strings ("address", "uint256", "bytes32", "string", "bytes")
    values: list of corresponding values
    """
    if len(types) != len(values):
        raise ValueError("types and values must have same length")
    
    result = b""
    for t, v in zip(types, values):
        if t == "address":
            result += encode_address(v)
        elif t == "uint256":
            result += encode_uint256(v)
        elif t == "bytes32":
            result += encode_bytes32(v)
        elif t == "string":
            result += encode_string(v)
        elif t == "bytes":
            result += encode_bytes(v)
        else:
            raise ValueError(f"Unsupported type: {t}")
    return result


def decode(types: list, data: bytes) -> list:
    """
    Decode a byte string according to types.
    
    types: list of type strings
    data: encoded bytes
    """
    result = []
    offset = 0
    for t in types:
        if t == "address":
            result.append(decode_address(data[offset:offset+20]))
            offset += 20
        elif t == "uint256":
            result.append(decode_uint256(data[offset:offset+32]))
            offset += 32
        elif t == "bytes32":
            result.append(decode_bytes32(data[offset:offset+32]))
            offset += 32
        elif t == "string":
            # For simplicity, assume string is at end or we need offset tracking
            # This basic implementation assumes fixed-size types first
            raise NotImplementedError("Dynamic types require offset tracking")
        elif t == "bytes":
            raise NotImplementedError("Dynamic types require offset tracking")
        else:
            raise ValueError(f"Unsupported type: {t}")
    return result
