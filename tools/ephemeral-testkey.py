#!/usr/bin/env python3
"""
Generate ephemeral test keys for Sepolia/Bitcoin-testnet.

Rules:
- Testnet only (Sepolia, Bitcoin testnet).
- Keys are ephemeral, chmod 600, stored under a test dir.
- Never commit to git.
- No mainnet, no real wallets.
"""

import os
import sys
import tempfile
import secrets


def generate_ephemeral_testkey(network: str = "sepolia") -> str:
    """
    Generate an ephemeral private key for the specified testnet.
    
    Args:
        network: 'sepolia' or 'bitcoin-testnet'
        
    Returns:
        Path to the generated key file (chmod 600)
    """
    if network not in ("sepolia", "bitcoin-testnet"):
        raise ValueError(f"Unsupported network: {network}. Use 'sepolia' or 'bitcoin-testnet'.")
    
    # Generate 32-byte private key
    private_key = secrets.token_bytes(32)
    
    # Create test directory
    test_dir = os.path.join(tempfile.gettempdir(), "cios_test_keys")
    os.makedirs(test_dir, mode=0o700, exist_ok=True)
    
    # Write key file
    key_filename = f"{network}_ephemeral_{secrets.token_hex(8)}.key"
    key_path = os.path.join(test_dir, key_filename)
    
    with open(key_path, "wb") as f:
        f.write(private_key)
    
    # Set permissions to 600
    os.chmod(key_path, 0o600)
    
    return key_path


def main():
    if len(sys.argv) > 1:
        network = sys.argv[1]
    else:
        network = "sepolia"
    
    try:
        key_path = generate_ephemeral_testkey(network)
        print(f"Ephemeral test key generated: {key_path}")
        print("Reminder: This key is for testing only. Do not commit to git.")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
