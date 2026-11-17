"""
Pure Python EIP-55 checksummed address validation.
"""

import hashlib


def is_valid_checksummed_address(address: str) -> bool:
    """
    Validate an EIP-55 checksummed Ethereum address.
    
    Args:
        address: The address string to validate.
        
    Returns:
        True if the address is valid and has correct EIP-55 checksum, False otherwise.
    """
    if not isinstance(address, str):
        return False
    
    # Remove 0x prefix if present
    if address.startswith("0x"):
        addr = address[2:]
    else:
        addr = address
    
    # Check length (40 hex characters)
    if len(addr) != 40:
        return False
    
    # Check all characters are valid hex
    try:
        int(addr, 16)
    except ValueError:
        return False
    
    # Compute EIP-55 checksum
    addr_lower = addr.lower()
    hash_hex = hashlib.sha3_256(addr_lower.encode("utf-8")).hexdigest()
    
    # Verify each character
    for i, char in enumerate(addr):
        if char.isalpha():
            if int(hash_hex[i], 16) >= 8:
                if char != char.upper():
                    return False
            else:
                if char != char.lower():
                    return False
    
    return True
