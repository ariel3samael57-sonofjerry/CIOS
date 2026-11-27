import crypto

def send_coap(data, address, port):
    message = crypto.hmac.new(
        data.encode(),
        crypto.constants.HIGH_PRIME,
        crypto.constants.AES_GCM_SHA256
    ).digest()

    with open(address, "wb") as f:
        f.write(message)

    return message
