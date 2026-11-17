"""
Pure Python encoding utilities for Skynet web3 module.

Provides:
- hex_to_bytes / bytes_to_hex
- rlp_encode / rlp_decode
- base58_encode / base58_decode

No external dependencies. Standard library only.
"""

import binascii


def hex_to_hex_str(hex_str: str) -> bytes:
    """Convert a hex string (with or without 0x prefix) to bytes."""
    if hex_str.startswith("0x") or hex_str.startswith("0X"):
        hex_str = hex_str[2:]
    if len(hex_str) % 2 != 0:
        hex_str = "0" + hex_str
    return binascii.unhexlify(hex_str)


def bytes_to_hex(data: bytes) -> str:
    """Convert bytes to a 0x-prefixed hex string."""
    return "0x" + binascii.hexlify(data).decode("ascii")


def rlp_encode(item) -> bytes:
    """
    Encode an item using RLP (Recursive Length Prefix).
    
    Supported types:
    - bytes: encoded as-is with length prefix
    - str: encoded as UTF-8 bytes
    - int: encoded as minimal big-endian bytes (0 becomes b'')
    - list/tuple: recursively encoded, then prefixed with list length
    """
    if isinstance(item, str):
        item = item.encode("utf-8")
    
    if isinstance(item, int):
        if item == 0:
            item = b""
        else:
            # Minimal big-endian representation
            length = (item.bit_length() + 7) // 8
            item = item.to_bytes(length, byteorder="big")
    
    if isinstance(item, (bytes, bytearray)):
        item = bytes(item)
        if len(item) == 1 and item[0] < 0x80:
            return item
        elif len(item) <= 55:
            return bytes([0x80 + len(item)]) + item
        else:
            length_bytes = len(item).to_bytes((len(item).bit_length() + 7) // 8, byteorder="big")
            return bytes([0xb7 + len(length_bytes)]) + length_bytes + item
    
    if isinstance(item, (list, tuple)):
        encoded_items = b"".join(rlp_encode(i) for i in item)
        if len(encoded_items) <= 55:
            return bytes([0xc0 + len(encoded_items)]) + encoded_items
        else:
            length_bytes = len(encoded_items).to_bytes((len(encoded_items).bit_length() + 7) // 8, byteorder="big")
            return bytes([0xf7 + len(length_bytes)]) + length_bytes + encoded_items
    
    raise TypeError(f"Cannot RLP encode type: {type(item)}")


def rlp_decode(data: bytes):
    """
    Decode RLP-encoded data.
    
    Returns:
    - bytes for string items
    - list for list items
    """
    if not data:
        raise ValueError("Empty RLP data")
    
    def _decode(data: bytes, offset: int = 0):
        if offset >= len(data):
            raise ValueError("Unexpected end of data")
        
        prefix = data[offset]
        
        if prefix < 0x80:
            return data[offset], offset + 1
        
        if prefix <= 0xb7:
            length = prefix - 0x80
            start = offset + 1
            end = start + length
            if end > len(data):
                raise ValueError("String extends beyond data")
            return data[start:end], end
        
        if prefix <= 0xbf:
            length_of_length = prefix - 0xb7
            if length_of_length == 0:
                raise ValueError("Invalid length of length")
            length_bytes = data[offset + 1:offset + 1 + length_of_length]
            if len(length_bytes) < length_of_length:
                raise ValueError("Length bytes extend beyond data")
            length = int.from_bytes(length_bytes, byteorder="big")
            start = offset + 1 + length_of_length
            end = start + length
            if end > len(data):
                raise ValueError("String extends beyond data")
            return data[start:end], end
        
        if prefix <= 0xf7:
            length = prefix - 0xc0
            start = offset + 1
            end = start + length
            if end > len(data):
                raise ValueError("List extends beyond data")
            items = []
            pos = start
            while pos < end:
                item, pos = _decode(data, pos)
                items.append(item)
            return items, end
        
        if prefix <= 0xff:
            length_of_length = prefix - 0xf7
            if length_of_length == 0:
                raise ValueError("Invalid length of length")
            length_bytes = data[offset + 1:offset + 1 + length_of_length]
            if len(length_bytes) < length_of_length:
                raise ValueError("Length bytes extend beyond data")
            length = int.from_bytes(length_bytes, byteorder="big")
            start = offset + 1 + length_of_length
            end = start + length
            if end > len(data):
                raise ValueError("List extends beyond data")
            items = []
            pos = start
            while pos < end:
                item, pos = _decode(data, pos)
                items.append(item)
            return items, end
        
        raise ValueError(f"Invalid RLP prefix: {prefix:#x}")
    
    result, _ = _decode(data)
    return result


def base58_encode(data: bytes) -> str:
    """Encode bytes to Base58 string (Bitcoin alphabet)."""
    alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    num = int.from_bytes(data, byteorder="big")
    result = []
    while num > 0:
        num, rem = divmod(num, 58)
        result.append(alphabet[rem])
    # Preserve leading zeros
    for byte in data:
        if byte == 0:
            result.append(alphabet[0])
        else:
            break
    return "".join(reversed(result))


def base58_decode(s: str) -> bytes:
    """Decode Base58 string to bytes."""
    alphabet = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    num = 0
    for char in s:
        if char not in alphabet:
            raise ValueError(f"Invalid Base58 character: {char}")
        num = num * 58 + alphabet.index(char)
    # Determine byte length
    length = (num.bit_length() + 7) // 8
    result = num.to_bytes(length, byteorder="big") if length > 0 else b""
    # Add leading zeros
    for char in s:
        if char == alphabet[0]:
            result = b"\x00" + result
        else:
            break
    return result
