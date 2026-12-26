"""Shared collectors for the OANDA maintenance snapshot / health check.

Read-only: bot state files + OANDA GET reads via OandaReadOnlyClient
(PaperGuard-enforced GET-only). Records account state and position
matches only -- never credential values, never the account id.
"""
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maintenance_guard as mg

STATE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'state')
BOT_STATES = {
    'main': 'paper-state.json',
    'scalp': 'scalp-paper-state.json',
    'shadow': 'shadow-sleeve-state.json',
    'stock': 'stock-paper-state.json',
}
PLANNED_MAINTENANCE_URL = 'https://www.oanda.com/planned-maintenance/'


def now_iso():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def tg_notify(msg):
    try:
        subprocess.run(['/root/cios/bin/tg-notify', msg],
                       timeout=30, capture_output=True)
    except Exception:
        pass


def bot_positions():
    """Compact open-position view per paper book (pair -> direction/size)."""
    out = {}
    for book, fname in BOT_STATES.items():
        path = os.path.join(STATE_DIR, fname)
        try:
            with open(path) as f:
                st = json.load(f)
        except Exception as e:
            out[book] = {'error': str(e)[:80]}
            continue
        pos = {}
        for pair, p in (st.get('positions') or {}).items():
            pos[pair] = {
                'direction': p.get('direction'),
                'units': p.get('units', p.get('shares')),
                'entry': p.get('entry'),
            }
        out[book] = {'positions': pos, 'cash': st.get('cash'),
                     'trades': st.get('trades')}
    return out


def watched_pairs():
    pairs = []
    try:
        with open(os.path.join(STATE_DIR, 'strategy.json')) as f:
            cfg = json.load(f)
        pairs = list(cfg.get('pairs') or [])
    except Exception:
        pass
    if not pairs:
        try:
            with open(os.path.join(STATE_DIR, 'candles-cache.json')) as f:
                pairs = list(json.load(f).keys())
        except Exception:
            pass
    return pairs


def oanda_reads(client=None):
    """Account state + pricing via GET only. No ids or secrets recorded."""
    from oanda_client import OandaReadOnlyClient
    client = client or OandaReadOnlyClient()
    reads = {'reachable': False}
    accts = client.accounts()
    acct_list = (accts or {}).get('accounts') or []
    if not acct_list:
        reads['error'] = 'no accounts returned'
        return reads
    acct_id = acct_list[0].get('id')
    summary = client.get('/accounts/%s/summary' % acct_id)
    acct = (summary or {}).get('account') or {}
    reads['account'] = {
        'balance': acct.get('balance'),
        'nav': acct.get('NAV'),
        'open_trade_count': acct.get('openTradeCount'),
        'open_position_count': acct.get('openPositionCount'),
        'pending_order_count': acct.get('pendingOrderCount'),
        'currency': acct.get('currency'),
    }
    trades = client.get('/accounts/%s/openTrades' % acct_id)
    open_trades = (trades or {}).get('trades') or []
    reads['open_trades'] = [
        {'instrument': t.get('instrument'),
         'units': t.get('currentUnits'),
         'price': t.get('price')} for t in open_trades]
    pairs = watched_pairs()
    prices = {}
    if pairs:
        pr = client.pricing(acct_id, pairs)
        for row in (pr or {}).get('prices') or []:
            bids = row.get('bids') or [{}]
            asks = row.get('asks') or [{}]
            prices[row.get('instrument')] = {
                'bid': bids[0].get('price'),
                'ask': asks[0].get('price'),
                'tradeable': row.get('tradeable'),
                'time': row.get('time'),
            }
    reads['prices'] = prices
    reads['reachable'] = True
    return reads


def recheck_maintenance_page():
    """The single permitted pre-window recheck of OANDA's own page."""
    rec = {'url': PLANNED_MAINTENANCE_URL, 'checked_utc': now_iso()}
    try:
        req = urllib.request.Request(
            PLANNED_MAINTENANCE_URL,
            headers={'User-Agent': 'cios-maintenance-recheck'})
        with urllib.request.urlopen(req, timeout=20) as r:
            body = r.read().decode('utf-8', 'replace')
        rec['http_ok'] = True
        rec['mentions_dec_11'] = ('11 December' in body or
                                  'December 11' in body)
        rec['mentions_nov_28'] = ('November 28' in body or
                                  '28 November' in body)
    except Exception as e:
        rec['http_ok'] = False
        rec['error'] = str(e)[:120]
    return rec


def collect_snapshot():
    return {
        'taken_utc': now_iso(),
        'bot': bot_positions(),
        'oanda': oanda_reads(),
    }
