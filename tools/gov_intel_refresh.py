import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def refresh_gov_ip_intel(path):
    try:
        with open(path) as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        logger.error("malformed records: %s", e)
        data = []
    valid = [r for r in data if isinstance(r, dict) and 'ip' in r]
    skipped = len(data) - len(valid)
    logger.info("refresh complete: %d valid, %d skipped", len(valid), skipped)
    return valid
