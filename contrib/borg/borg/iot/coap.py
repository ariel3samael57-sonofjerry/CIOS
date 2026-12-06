"""Borg IoT CoAP message authentication helper.

Provides an HMAC-SHA256 digest over a CoAP payload so receivers can
verify authenticity. The previous version imported a nonexistent
crypto module and wrote the digest to a file named by the network
address; both were doc-job stub artifacts. Real CoAP UDP transport is
Borg repair-chain work (gate #1878 cleared 2026-12-06).
"""

import hashlib
import hmac


def send_coap(data, address, port, key=b""):
    """Return the HMAC-SHA256 digest of *data* for a CoAP message.

    ``address``/``port`` identify the intended peer; transport is not
    yet wired (see module docstring), so this only computes and
    returns the authenticated digest.
    """
    if isinstance(data, str):
        data = data.encode()
    return hmac.new(key, data, hashlib.sha256).digest()
