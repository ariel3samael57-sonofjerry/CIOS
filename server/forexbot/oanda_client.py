"""OANDA read-only client (live API, price data only).

- GET requests only. PaperGuard blocks any other method and refuses to run
  unless live trading is disabled.
- The API key is read from /root/.config/cios/oanda.env and is NEVER logged.
- Every request is appended to state/request-log.jsonl (method, path, status,
  timestamp) so a non-GET or an order can be audited.
"""

import json
import os
import time
import urllib.error
import urllib.request

from paper_guard import PaperGuard, PaperGuardError

ENV_PATH = '/root/.config/cios/oanda.env'
BASE_URL = 'https://api-fxpractice.oanda.com/v3'
STATE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'state')
REQUEST_LOG = os.path.join(STATE_DIR, 'request-log.jsonl')


def _load_key():
    flags = {}
    with open(ENV_PATH) as f:
        for line in f:
            line = line.strip()
            if line and '=' in line:
                k, v = line.split('=', 1)
                flags[k.strip()] = v.strip()
    key = flags.get('OANDA_API_KEY')
    if not key:
        raise PaperGuardError('oanda.env has no OANDA_API_KEY')
    return key


class OandaReadOnlyClient:
    """Read-only GET client. Any non-GET is refused by PaperGuard."""

    def __init__(self):
        self.guard = PaperGuard()
        self.guard.check()
        self._key = _load_key()
        os.makedirs(STATE_DIR, exist_ok=True)

    def _log(self, method, path, status):
        rec = {'ts': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
               'method': method, 'path': path, 'status': status}
        with open(REQUEST_LOG, 'a') as f:
            f.write(json.dumps(rec) + '\n')

    def get(self, path, tries=4):
        """GET only. Retries on transient 5xx with backoff."""
        self.guard.assert_get_only('GET')
        last = None
        for attempt in range(tries):
            req = urllib.request.Request(
                BASE_URL + path,
                headers={'Authorization': 'Bearer ' + self._key},
                method='GET')
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    body = json.loads(r.read())
                    self._log('GET', path, r.status)
                    return body
            except urllib.error.HTTPError as e:
                last = e.code
                self._log('GET', path, e.code)
                if e.code in (429, 500, 502, 503, 520, 521, 522, 523, 524):
                    time.sleep(5 * (attempt + 1))
                    continue
                raise
            except Exception as e:
                last = str(e)[:100]
                self._log('GET', path, -1)
                time.sleep(5 * (attempt + 1))
        raise RuntimeError('GET %s failed after %d tries (last=%s)' % (path, tries, last))

    # ---- read-only endpoints ----
    def accounts(self):
        return self.get('/accounts')

    def instruments(self, account_id):
        return self.get('/accounts/%s/instruments' % account_id)

    def candles(self, instrument, granularity='H4', count=400, price='M'):
        return self.get('/instruments/%s/candles?granularity=%s&count=%d&price=%s'
                        % (instrument, granularity, count, price))

    def pricing(self, account_id, instruments):
        return self.get('/accounts/%s/pricing?instruments=%s'
                        % (account_id, ','.join(instruments)))


if __name__ == '__main__':
    c = OandaReadOnlyClient()
    print('accounts:', json.dumps(c.accounts())[:200])
