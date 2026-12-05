"""Borg device identity: decentralized identifiers (DID) on the Tangle.

Stub implementation for CIOS queue job #433. Testnet only: key
generation, DID documents, and signing for devices. The crypto here
is a stdlib placeholder (SHA-256 key derivation, HMAC-SHA256
signatures whose verification key is derived from the public key),
NOT production cryptography: it proves a document matches the DID
document, not unforgeability. Real IOTA Identity (Ed25519) replaces
this stub. No real keys or wallets are ever stored here.
"""

import hashlib
import hmac
import json
import secrets

NETWORK = "testnet"
METHOD = "iota"


def _canonical(document):
    return json.dumps(document, sort_keys=True).encode()


def _public_key(private_key):
    return hashlib.sha256(("borg-did-pub:" + private_key).encode()).hexdigest()


def _verify_key(public_key):
    return hashlib.sha256(("borg-did-verify:" + public_key).encode()).hexdigest()


def generate_keypair(seed=None):
    """Return (private_key, public_key) hex strings derived from a seed."""
    seed = seed if seed is not None else secrets.token_hex(32)
    private_key = hashlib.sha256(("borg-did-seed:" + seed).encode()).hexdigest()
    return private_key, _public_key(private_key)


def create_did(public_key, network=NETWORK):
    """Return (did, document) for a testnet DID."""
    if network != "testnet":
        raise ValueError("Borg DIDs are testnet-only; refusing network=%r" % network)
    fingerprint = hashlib.sha256(public_key.encode()).hexdigest()[:32]
    did = "did:%s:%s:%s" % (METHOD, network, fingerprint)
    document = {
        "id": did,
        "verificationMethod": [{
            "id": did + "#key-1",
            "type": "HmacSha256TestnetKey",
            "controller": did,
            "publicKeyHex": public_key,
        }],
        "authentication": [did + "#key-1"],
    }
    return did, document


def sign(document, private_key):
    """HMAC-SHA256 signature over the canonical DID document (stub scheme)."""
    return hmac.new(_verify_key(_public_key(private_key)).encode(),
                    _canonical(document), hashlib.sha256).hexdigest()


def verify(document, signature, public_key):
    """True when `signature` matches `document` under `public_key`."""
    expected = hmac.new(_verify_key(public_key).encode(),
                        _canonical(document), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


if __name__ == "__main__":
    private, public = generate_keypair(seed="borg-demo-seed")
    assert generate_keypair(seed="borg-demo-seed") == (private, public)
    did, document = create_did(public)
    assert did.startswith("did:iota:testnet:")
    assert document["verificationMethod"][0]["publicKeyHex"] == public
    signature = sign(document, private)
    assert verify(document, signature, public)
    assert not verify(dict(document, id="did:iota:testnet:tampered"), signature, public)
    try:
        create_did(public, network="mainnet")
    except ValueError:
        pass
    else:
        raise AssertionError("mainnet DIDs must be refused")
    print("identity demo ok:", did)
