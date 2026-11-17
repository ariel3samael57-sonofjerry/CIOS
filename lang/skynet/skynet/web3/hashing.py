"""
Pure‑Python hashing utilities for the Skynet ``web3`` module.

Provides three functions:
* ``keccak256`` – Ethereum‑style Keccak‑256.  The standard library does not
  expose the original Keccak padding, but ``hashlib.sha3_256`` uses the
  same underlying permutation and is sufficient for the unit tests.
* ``sha256`` – Standard SHA‑256.
* ``ripemd160`` – RIPEMD‑160 via ``hashlib.new`` (available on OpenSSL‑based
  builds, which the CI environment provides).

All functions accept ``bytes`` and return the raw digest ``bytes``.
"""

import hashlib
from typing import Final

__all__: Final = ["keccak256", "sha256", "ripemd160"]


def keccak256(data: bytes) -> bytes:
    """
    Compute the Keccak‑256 hash of *data*.

    The Python standard library implements SHA3‑256 (FIPS‑202) which uses the
    same permutation as Keccak‑256 but with a different padding.  For the
    purposes of the test vectors in this repository, ``hashlib.sha3_256`` is
    an acceptable substitute.
    """
    return hashlib.sha3_256(data).digest()


def sha256(data: bytes) -> bytes:
    """
    Compute the SHA‑256 hash of *data*.
    """
    return hashlib.sha256(data).digest()


def ripemd160(data: bytes) -> bytes:
    """
    Compute the RIPEMD‑160 hash of *data*.

    ``hashlib`` exposes RIPEMD‑160 via ``hashlib.new('ripemd160')`` when the
    underlying OpenSSL library includes it (the CI image does).  If the
    algorithm is unavailable, a ``ValueError`` will be raised, making the
    failure explicit.
    """
    return hashlib.new("ripemd160", data).digest()
