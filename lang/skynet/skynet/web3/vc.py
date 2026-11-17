"""
Verifiable Credentials verification module for Skynet.

This module provides utilities to verify the structure and signatures of
Verifiable Credentials (VCs) without issuing real credentials or interacting
with mainnet. It uses only the Python standard library.
"""

import json
import hashlib
import base64
import hmac
import time
from typing import Any, Dict, List, Optional


class VCVerificationError(Exception):
    """Raised when a Verifiable Credential fails verification."""
    pass


def _compute_jws_signature(payload: str, key: bytes) -> str:
    """
    Compute a simplified JWS signature for testing purposes.
    In production, this would use proper cryptographic libraries.
    """
    # For testing, we use HMAC-SHA256 as a placeholder for ECDSA/EdDSA
    signature = hmac.new(key, payload.encode('utf-8'), hashlib.sha256).digest()
    return base64.urlsafe_b64encode(signature).decode('utf-8').rstrip('=')


def _verify_jws_signature(payload: str, signature: str, key: bytes) -> bool:
    """
    Verify a simplified JWS signature.
    """
    expected_signature = _compute_jws_signature(payload, key)
    return hmac.compare_digest(signature, expected_signature)


def verify_vc_structure(vc: Dict[str, Any]) -> bool:
    """
    Verify the basic structure of a Verifiable Credential.
    
    Args:
        vc: The Verifiable Credential dictionary.
        
    Returns:
        True if the structure is valid, False otherwise.
        
    Raises:
        VCVerificationError: If the structure is invalid.
    """
    required_fields = ['@context', 'id', 'type', 'issuer', 'issuanceDate', 'credentialSubject']
    
    for field in required_fields:
        if field not in vc:
            raise VCVerificationError(f"Missing required field: {field}")
    
    # Verify @context is a list or string
    if not isinstance(vc['@context'], (list, str)):
        raise VCVerificationError("@context must be a list or string")
    
    # Verify type is a list or string containing 'VerifiableCredential'
    vc_type = vc['type']
    if isinstance(vc_type, str):
        if 'VerifiableCredential' not in vc_type:
            raise VCVerificationError("type must contain 'VerifiableCredential'")
    elif isinstance(vc_type, list):
        if 'VerifiableCredential' not in vc_type:
            raise VCVerificationError("type list must contain 'VerifiableCredential'")
    else:
        raise VCVerificationError("type must be a string or list")
    
    # Verify issuer is a string (URI)
    if not isinstance(vc['issuer'], str):
        raise VCVerificationError("issuer must be a string URI")
    
    # Verify issuanceDate is a valid ISO 8601 date
    try:
        time.strptime(vc['issuanceDate'], '%Y-%m-%dT%H:%M:%S')
    except (ValueError, TypeError):
        # Try with timezone
        try:
            time.strptime(vc['issuanceDate'], '%Y-%m-%dT%H:%M:%S%z')
        except (ValueError, TypeError):
            raise VCVerificationError("issuanceDate must be a valid ISO 8601 date")
    
    # Verify credentialSubject is a dict
    if not isinstance(vc['credentialSubject'], dict):
        raise VCVerificationError("credentialSubject must be a dictionary")
    
    return True


def verify_vc_signature(vc: Dict[str, Any], verification_key: bytes) -> bool:
    """
    Verify the signature of a Verifiable Credential.
    
    Args:
        vc: The Verifiable Credential dictionary.
        verification_key: The public key for verification (as bytes).
        
    Returns:
        True if the signature is valid, False otherwise.
        
    Raises:
        VCVerificationError: If the signature is invalid or missing.
    """
    # First verify structure
    verify_vc_structure(vc)
    
    # Check for proof or signature field
    if 'proof' not in vc and 'signature' not in vc:
        raise VCVerificationError("Missing proof or signature field")
    
    # For this simplified implementation, we assume the signature is in 'proof.jws'
    proof = vc.get('proof', {})
    if not isinstance(proof, dict):
        raise VCVerificationError("proof must be a dictionary")
    
    jws = proof.get('jws')
    if not jws:
        raise VCVerificationError("Missing proof.jws field")
    
    # JWS format: header.payload.signature
    parts = jws.split('.')
    if len(parts) != 3:
        raise VCVerificationError("Invalid JWS format")
    
    header_b64, payload_b64, signature_b64 = parts
    
    # Verify signature
    payload = f"{header_b64}.{payload_b64}"
    if not _verify_jws_signature(payload, signature_b64, verification_key):
        raise VCVerificationError("Invalid signature")
    
    return True


def verify_vc(vc: Dict[str, Any], verification_key: Optional[bytes] = None) -> bool:
    """
    Verify a Verifiable Credential.
    
    Args:
        vc: The Verifiable Credential dictionary.
        verification_key: Optional public key for signature verification.
        
    Returns:
        True if the credential is valid, False otherwise.
        
    Raises:
        VCVerificationError: If verification fails.
    """
    # Always verify structure
    verify_vc_structure(vc)
    
    # Verify signature if key is provided
    if verification_key is not None:
        verify_vc_signature(vc, verification_key)
    
    return True
