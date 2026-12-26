"""Forex PaperGuard — hard safety guard for the forex arm.

Refuses to run if live trading is enabled, and blocks any non-GET request
to the OANDA API. This is a separate, testable guard (not an if-statement
buried in the bot): every entry point calls PaperGuard().check() first.

Paper only. No live orders, no real money, ever.
"""

import os

ENV_PATH = '/root/.config/cios/oanda.env'


class PaperGuardError(Exception):
    pass


def load_flags(path=ENV_PATH):
    flags = {}
    try:
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line or '=' not in line:
                    continue
                k, v = line.split('=', 1)
                flags[k.strip()] = v.strip()
    except FileNotFoundError:
        raise PaperGuardError('PaperGuard: oanda.env not found at %s' % path)
    return flags


class PaperGuard:
    """Hard gate. Call .check() before any OANDA access or paper loop."""

    def __init__(self, path=ENV_PATH):
        self.flags = load_flags(path)

    def check(self):
        """Raise PaperGuardError unless the env is paper/read-only."""
        live = self.flags.get('LIVE_TRADING', '').lower()
        if live not in ('false', '0', 'no', ''):
            raise PaperGuardError(
                'PaperGuard: LIVE_TRADING=%r — refusing to run' % live)
        allowed = self.flags.get('OANDA_ORDERS_ALLOWED', '').lower()
        if allowed not in ('false', '0', 'no', ''):
            raise PaperGuardError(
                'PaperGuard: OANDA_ORDERS_ALLOWED=%r — refusing to run' % allowed)
        oenv = self.flags.get('OANDA_ENV', '')
        if 'live' in oenv.lower() and 'readonly' not in oenv.lower() and 'practice' not in oenv.lower():
            raise PaperGuardError(
                'PaperGuard: OANDA_ENV=%r is live without read-only — refusing to run' % oenv)
        return True

    def assert_get_only(self, method):
        """Block any non-GET request to the OANDA API."""
        if method.upper() != 'GET':
            raise PaperGuardError(
                'PaperGuard: non-GET request blocked (%s)' % method)
        return True


if __name__ == '__main__':
    PaperGuard().check()
    print('PaperGuard: OK (paper-only, read-only)')
