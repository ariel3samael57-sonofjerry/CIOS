"""Instrument tracker — lists ALL available OANDA instruments.

Tries the authoritative /accounts/{id}/instruments endpoint first. If that
endpoint is down (OANDA maintenance returns 503/520), falls back to the
cached probe list (instruments-probe.json, confirmed live via the candles
endpoint) so tracking never stops. The authoritative list is re-fetched and
cached whenever it succeeds. Cached list is saved to state/instruments.json.
"""

import json
import os
import time

from oanda_client import OandaReadOnlyClient

BASE = os.path.dirname(os.path.abspath(__file__))
PROBE_PATH = os.path.join(BASE, 'instruments-probe.json')
STATE_PATH = os.path.join(BASE, 'state', 'instruments.json')

NON_FX_PREFIX = ('XAU', 'XAG', 'XPT', 'XPD', 'US30', 'NAS100', 'UK100', 'DE30',
                 'FR40', 'EU50', 'JP225', 'AU200', 'CH20', 'NL25', 'HK33',
                 'SG30', 'CN50', 'IN50', 'BCO', 'NATGAS', 'SOYBN', 'WHEAT',
                 'CORN', 'SUGAR', 'USB10Y', 'USB30Y', 'DE10YB', 'UK10YB',
                 'BTC', 'ETH', 'LTC', 'BCH', 'US500')


def fx_pairs(names):
    return [n for n in names if not n.startswith(NON_FX_PREFIX)]


def refresh_instruments(client=None):
    """Return (names, source). source is 'oanda' or 'probe-cache'."""
    client = client or OandaReadOnlyClient()
    try:
        accts = client.accounts()
        aid = accts['accounts'][0]['id']
        data = client.instruments(aid)
        names = sorted(i['name'] for i in data.get('instruments', []))
        source = 'oanda'
    except Exception as e:
        names = None
        source = 'probe-cache (%s)' % (type(e).__name__)
    if not names:
        with open(PROBE_PATH) as f:
            probe = json.load(f)
        names = sorted(probe['instruments'])
        source = 'probe-cache'
    rec = {'updated': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
           'source': source, 'count': len(names), 'instruments': names,
           'fx_count': len(fx_pairs(names)), 'fx_pairs': fx_pairs(names)}
    with open(STATE_PATH, 'w') as f:
        json.dump(rec, f, indent=1)
    return names, source


if __name__ == '__main__':
    names, source = refresh_instruments()
    print('instruments: %d (source=%s), fx pairs: %d' % (len(names), source, len(fx_pairs(names))))
