def create_iota_channel(device_id):
    """Borg IOTA Streams channel stub (testnet only)."""
    return {"channel": f"iota-streams-{device_id}", "state": "created"}

def publish_feed(channel, data):
    """Authenticated device data feed stub."""
    return {"status": "published", "channel": channel}
