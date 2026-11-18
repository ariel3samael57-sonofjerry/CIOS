"""
Skynet Web3 Event and Log Decoder.

This module provides utilities to decode event logs from generated smart contracts.
It uses only the Python standard library.
"""

import hashlib
import struct


def keccak256(data: bytes) -> bytes:
    """
    Compute a mock hash for event signatures.
    In a real implementation, this would use a proper Keccak-256 implementation.
    For this exercise, we use SHA-256 as a placeholder to ensure deterministic behavior
    without external dependencies.
    """
    return hashlib.sha256(data).digest()


def encode_topic(signature: str) -> bytes:
    """
    Encode an event signature into a 32-byte topic.
    """
    sig_bytes = signature.encode('utf-8')
    hash_bytes = keccak256(sig_bytes)
    return hash_bytes


def decode_address(data: bytes, offset: int = 0) -> str:
    """
    Decode an address from raw bytes.
    Assumes the address is 20 bytes long.
    """
    if len(data) < offset + 20:
        raise ValueError("Insufficient data to decode address")
    addr_bytes = data[offset:offset + 20]
    return '0x' + addr_bytes.hex()


def decode_uint256(data: bytes, offset: int = 0) -> int:
    """
    Decode a uint256 from raw bytes.
    """
    if len(data) < offset + 32:
        raise ValueError("Insufficient data to decode uint256")
    uint_bytes = data[offset:offset + 32]
    return int.from_bytes(uint_bytes, byteorder='big')


def decode_string(data: bytes, offset: int = 0) -> str:
    """
    Decode a dynamic string from raw bytes.
    The first 32 bytes represent the length, followed by the string data.
    """
    if len(data) < offset + 32:
        raise ValueError("Insufficient data to decode string length")
    length = decode_uint256(data, offset)
    if len(data) < offset + 32 + length:
        raise ValueError("Insufficient data to decode string content")
    str_bytes = data[offset + 32:offset + 32 + length]
    return str_bytes.decode('utf-8')


class EventDecoder:
    """
    Decodes event logs based on a predefined event signature.
    """

    def __init__(self, signature: str, topics: list, data: bytes):
        """
        Initialize the decoder.

        Args:
            signature: The event signature string (e.g., "Transfer(address,address,uint256)").
            topics: List of 32-byte topic hashes.
            data: The raw data payload.
        """
        self.signature = signature
        self.topics = topics
        self.data = data

    def decode(self) -> dict:
        """
        Decode the event log into a dictionary.

        Returns:
            A dictionary containing the decoded event fields.
        """
        if not self.topics:
            raise ValueError("No topics provided")

        # Verify the first topic matches the event signature
        expected_topic = encode_topic(self.signature)
        if self.topics[0] != expected_topic:
            raise ValueError("Topic mismatch: event signature does not match log topic")

        # Parse the signature to determine argument types
        # Simple parser for "Name(type1,type2,...)"
        if '(' not in self.signature or ')' not in self.signature:
            raise ValueError("Invalid event signature format")

        name_part = self.signature.split('(')[0]
        args_part = self.signature.split('(')[1].split(')')[0]

        if args_part:
            arg_types = [arg.strip() for arg in args_part.split(',')]
        else:
            arg_types = []

        result = {
            'name': name_part,
            'args': {}
        }

        # Decode indexed arguments from topics
        indexed_count = 0
        for i, arg_type in enumerate(arg_types):
            if i < len(self.topics) - 1:
                # This is an indexed argument
                topic_data = self.topics[i + 1]
                if arg_type == 'address':
                    # Address is right-aligned in the 32-byte topic
                    result['args'][f'arg{i}'] = decode_address(topic_data, 12)
                elif arg_type.startswith('uint'):
                    result['args'][f'arg{i}'] = decode_uint256(topic_data)
                else:
                    result['args'][f'arg{i}'] = topic_data.hex()
                indexed_count += 1

        # Decode non-indexed arguments from data
        data_offset = 0
        non_indexed_count = 0
        for i, arg_type in enumerate(arg_types):
            if i >= indexed_count:
                if arg_type == 'address':
                    result['args'][f'arg{i}'] = decode_address(self.data, data_offset)
                    data_offset += 32
                elif arg_type.startswith('uint'):
                    result['args'][f'arg{i}'] = decode_uint256(self.data, data_offset)
                    data_offset += 32
                elif arg_type == 'string':
                    result['args'][f'arg{i}'] = decode_string(self.data, data_offset)
                    # For simplicity, assume string length is stored in the first 32 bytes
                    # and the data follows. In real ABI, dynamic types have complex offsets.
                    str_len = decode_uint256(self.data, data_offset)
                    data_offset += 32 + str_len
                else:
                    result['args'][f'arg{i}'] = self.data[data_offset:data_offset + 32].hex()
                    data_offset += 32
                non_indexed_count += 1

        return result
