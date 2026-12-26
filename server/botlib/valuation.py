"""Mining-cost valuation for buy-and-hold — production cost as a
fair-value reference for mineable (proof-of-work) cryptocurrencies.

Paper-trading bots only. Paper only — never live trading, never real
money. Pure stdlib (``json``, ``time``, ``urllib``) — no third-party
dependencies.

The formula
-----------
A crypto's production cost sets a floor / fair-value reference: miners
will not keep selling below what it costs them to mint a coin, and fat
margins above cost invite more supply.  Production cost per coin is the
daily network energy cost divided by the coins mined per day::

    daily network energy cost
        = network hashrate (hashes/sec)
        x hardware efficiency (joules per hash)
        x 86400 seconds/day
        -> joules/day -> / 3.6e6 -> kWh/day
        x electricity price ($/kWh)

    coins mined per day
        = (86400 / block time in seconds) x block reward (coins/block)

    cost_per_coin = daily_energy_cost_usd / coins_mined_per_day

Unit handling (all explicit in :func:`production_cost`):

* hashrate [hash/s] x efficiency [J/hash] = power [J/s = W]
* power [W] x 86400 [s/day] = energy [J/day]
* energy [J/day] / 3.6e6 [J/kWh] = energy [kWh/day]
* energy [kWh/day] x price [$/kWh] = cost [$/day]
* blocks/day = 86400 [s/day] / block_time [s/block]
* coins/day = blocks/day x reward [coins/block]
* cost [$/day] / coins/day = cost [$/coin]

Electricity price is the roughest input (it varies hugely by region and
miner — hydro in Sichuan vs. retail in Germany), so the module NEVER
presents a single number as exact: :func:`fair_value` always reports the
cost under several electricity-price scenarios ($0.03 / $0.05 / $0.08 /
$0.10 per kWh by default) and the price/cost ratio under each.

The economics (documented honestly)
------------------------------------
* When price falls well below production cost, miners capitulate:
  unprofitable rigs switch off, hashrate falls, and new supply
  tightens. Historically that has marked long-term buying zones — it is
  a *valuation* statement, not a timing signal.
* When price is far above production cost, margins are fat: more rigs
  come online, hashrate rises, and new supply expands. The model says
  "expensive relative to cost", not "crash tomorrow".
* Hashrate follows price as well as leading it: a rising price pulls
  hashrate (and therefore production cost) up behind it, so the
  price/cost ratio is mean-reverting by construction. Never read a
  single ratio as a standalone trade trigger.

Limits — read before using any number from this module
------------------------------------------------------
* Long-term fair-value reference only, NOT a timing signal. It says
  nothing about next week. It belongs in the buy-and-hold / position
  strategy class, gated by the false-positive gate like everything else.
* Electricity costs vary hugely by region and miner; the scenarios
  bracket that, they do not resolve it.
* Hardware efficiency improves over time (new ASIC generations roughly
  halve J/hash every few years), which pushes production cost down for
  the same hashrate. The efficiency figures in :data:`COIN_PROFILES`
  are representative modern hardware, documented as assumptions, and
  must be revisited as new hardware ships.
* Fees are excluded: miners also earn transaction fees, so true
  break-even is slightly *below* the subsidy-only cost computed here
  (fees are small vs. the subsidy for most of these coins today, but
  the gap grows as subsidies halve).
* The model does NOT apply to non-mineable coins or proof-of-stake:
  ETH has been proof-of-stake since the Merge (Sep 2022) — there is no
  mining cost to compute, and :func:`fair_value` returns
  ``applicable: False`` rather than forcing a number. Same for SOL,
  XRP, ADA, and every other non-PoW coin in the Kraken universe.
* Merged mining (LTC + DOGE share the same Scrypt hashrate): charging
  the full network energy cost to LTC alone, or to DOGE alone,
  overstates both. :func:`merged_mining_value` allocates the shared
  energy cost by each coin's share of daily mining revenue and is the
  correct figure for those two coins; the standalone numbers are
  documented upper bounds.
* Zcash (NU7, activated 6 Nov 2026): block target is now 25 s (was
  75 s) and the per-block subsidy is 0.52083333 ZEC (was 1.5625) —
  daily issuance is unchanged (~1,800 ZEC/day). The halving interval
  tripled to 5,040,000 blocks so the halving calendar is unchanged.

Free public data sources (no key, no account — see ``datasources.py``
for the standing rule; nothing here ever sends a credential):

* BTC hashrate — mempool.space public API
  (``/api/v1/mining/hashrate/3d``, ``currentHashrate``).
* LTC hashrate — litecoinspace.org, same mempool.space API shape.
* BCH / DOGE / ZEC / XMR — Blockchair public ``/stats`` endpoint
  (no key): ``hashrate_24h`` where present, otherwise derived from
  ``difficulty`` via :func:`hashrate_from_difficulty`.
* ETC hashrate — GAP: no free no-key API was found (Blockchair
  returns 404 for ``ethereum-classic``; CoinWarz/K1Pool publish it
  only as web pages). :func:`fetch_network_stats` records the gap and
  falls back to a documented stale figure (185 TH/s, K1Pool,
  27 Nov 2026), clearly labelled ``stale: True`` — never as live.
* Prices — Kraken public Ticker (no key), falling back to the
  CoinGecko free simple-price API.

All fetchers fail gracefully: on any network/parse error they return
``{"ok": False, ...}`` and never raise.
"""

import json
import time
import urllib.error
import urllib.parse
import urllib.request

__all__ = [
    "production_cost",
    "hashrate_from_difficulty",
    "coin_profile",
    "fetch_network_stats",
    "fetch_price_usd",
    "fair_value",
    "merged_mining_value",
    "valuation_signal",
    "valuation_strategy",
    "register_valuation_strategies",
    "COIN_PROFILES",
    "NOT_APPLICABLE",
    "ELEC_SCENARIOS",
    "is_mineable",
]

# ---------------------------------------------------------------- constants

SECONDS_PER_DAY = 86400
JOULES_PER_KWH = 3.6e6

#: Default electricity-price scenarios ($/kWh). Never present one alone.
ELEC_SCENARIOS = (0.03, 0.05, 0.08, 0.10)

#: Reference scenario used for the headline price/cost ratio and signal.
REFERENCE_ELEC_PRICE = 0.05

#: Signal thresholds on price / production cost (at the reference price).
#: price <= buy_below x cost -> +1 (long-bias); price >= caution_above
#: x cost -> -1 (caution); in between -> 0 (neutral).
DEFAULT_BUY_BELOW = 1.0
DEFAULT_CAUTION_ABOVE = 2.5

USER_AGENT = "CIOS-paper-bot/1.0 (CIOS paper-trading research; public data only)"

# ---------------------------------------------------------------- profiles

# Efficiency figures are REPRESENTATIVE MODERN HARDWARE (manufacturer
# specs, Nov 2026) — assumptions, not measurements of the fleet. The
# fleet average is worse than the newest hardware for every coin, so
# costs computed here are closer to a lower bound than to a fleet
# average; the electricity scenarios bracket the remaining uncertainty.
# Revisit when new hardware generations ship.
#
#   BTC/BCH  17.5 J/TH  — Antminer S21: 200 TH/s @ 3500 W.
#   LTC/DOGE 0.21 J/MH — Antminer L9: 16.2 GH/s @ 3360 W (Scrypt).
#   ZEC      3.6 J/kSol — Antminer Z15: 420 kSol/s @ 1510 W (Equihash).
#   XMR      7.0 J/kH   — Ryzen 9 7950X-class CPU, ~18 kH/s @ ~125 W
#                        (RandomX is CPU-mined; rough by nature).
#   ETC      0.6 J/MH   — Bitmain E9 Pro: 3680 MH/s @ 2200 W (Ethash).

COIN_PROFILES = {
    "BTC": {
        "symbol": "BTC",
        "name": "Bitcoin",
        "mineable": True,
        "algorithm": "SHA-256",
        "efficiency_j_per_hash": 17.5e-12,  # 17.5 J/TH, Antminer S21
        "efficiency_note": "Antminer S21-class, 200 TH/s @ 3500 W; "
                           "fleet average is worse (S19-class ~29.5 J/TH)",
        "block_time_s": 600,
        "block_reward": 3.125,
        "halving_interval_blocks": 210000,
        "halving": "Every 210,000 blocks (~4 years). Last: 20 Apr 2024 "
                   "(6.25 -> 3.125 BTC). Next: ~Apr 2028, block 1,050,000 "
                   "(3.125 -> 1.5625 BTC).",
        "next_halving": {"block": 1050000, "approx_date": "2028-04",
                         "reward_after": 1.5625},
        "kraken_pair": "XXBTZUSD",
        "coingecko_id": "bitcoin",
        "hashrate_source": "mempool.space public API "
                           "(/api/v1/mining/hashrate/3d, currentHashrate)",
        "in_kraken_universe": True,
        "notes": "Largest PoW network; ~450 BTC/day issued.",
    },
    "LTC": {
        "symbol": "LTC",
        "name": "Litecoin",
        "mineable": True,
        "algorithm": "Scrypt (merged-mined with DOGE)",
        "efficiency_j_per_hash": 0.21e-6,  # 0.21 J/MH, Antminer L9
        "efficiency_note": "Antminer L9-class, 16.2 GH/s @ 3360 W; "
                           "older L7-class ~0.36 J/MH",
        "block_time_s": 150,
        "block_reward": 6.25,
        "halving_interval_blocks": 840000,
        "halving": "Every 840,000 blocks (~4 years). Last: 2 Aug 2023 "
                   "(12.5 -> 6.25 LTC). Next: ~27 Jul 2027, block 3,360,000 "
                   "(6.25 -> 3.125 LTC).",
        "next_halving": {"block": 3360000, "approx_date": "2027-07",
                         "reward_after": 3.125},
        "kraken_pair": "XLTCZUSD",
        "coingecko_id": "litecoin",
        "hashrate_source": "litecoinspace.org public API "
                           "(/api/v1/mining/hashrate/3d, currentHashrate)",
        "in_kraken_universe": True,
        "merged_mining": "DOGE",
        "notes": "Merged-mined with DOGE: the same Scrypt hashrate earns "
                 "both LTC and DOGE rewards. Use merged_mining_value() for "
                 "the allocated cost; the standalone figure charges the "
                 "full shared energy cost to LTC alone and is an upper bound.",
    },
    "BCH": {
        "symbol": "BCH",
        "name": "Bitcoin Cash",
        "mineable": True,
        "algorithm": "SHA-256",
        "efficiency_j_per_hash": 17.5e-12,  # 17.5 J/TH, Antminer S21
        "efficiency_note": "Same SHA-256 ASICs as BTC (Antminer S21-class)",
        "block_time_s": 600,
        "block_reward": 3.125,
        "halving_interval_blocks": 210000,
        "halving": "Every 210,000 blocks (~4 years), inherited from the "
                   "2017 fork. Last: 4 Apr 2024 (6.25 -> 3.125 BCH). Next: "
                   "~Apr 2028, block 1,050,000 (3.125 -> 1.5625 BCH).",
        "next_halving": {"block": 1050000, "approx_date": "2028-04",
                         "reward_after": 1.5625},
        "kraken_pair": "BCHUSD",
        "coingecko_id": "bitcoin-cash",
        "hashrate_source": "Blockchair public /stats (hashrate_24h)",
        "in_kraken_universe": True,
        "notes": "~450 BCH/day issued.",
    },
    "DOGE": {
        "symbol": "DOGE",
        "name": "Dogecoin",
        "mineable": True,
        "algorithm": "Scrypt (merged-mined with LTC)",
        "efficiency_j_per_hash": 0.21e-6,  # 0.21 J/MH, Antminer L9
        "efficiency_note": "Antminer L9-class, 16.2 GH/s @ 3360 W (Scrypt)",
        "block_time_s": 60,
        "block_reward": 10000.0,
        "halving_interval_blocks": None,
        "halving": "NONE — fixed 10,000 DOGE per block since 2015, no "
                   "halving schedule, uncapped supply (~14.4M DOGE/day).",
        "next_halving": None,
        "kraken_pair": "XDGUSD",
        "coingecko_id": "dogecoin",
        "hashrate_source": "Blockchair public /stats (difficulty, "
                           "converted via hashrate_from_difficulty)",
        "in_kraken_universe": True,
        "merged_mining": "LTC",
        "notes": "Merged-mined with LTC: the same Scrypt hashrate earns "
                 "both DOGE and LTC rewards. Use merged_mining_value() for "
                 "the allocated cost; the standalone figure charges the "
                 "full shared energy cost to DOGE alone and is an upper bound.",
    },
    "ZEC": {
        "symbol": "ZEC",
        "name": "Zcash",
        "mineable": True,
        "algorithm": "Equihash 200,9",
        "efficiency_j_per_hash": 3.6e-3,  # 3.6 J/kSol, Antminer Z15
        "efficiency_note": "Antminer Z15-class, 420 kSol/s @ 1510 W; "
                           "newer Z15 Pro-class ~3.0 J/kSol",
        "block_time_s": 25,
        "block_reward": 0.52083333,
        "halving_interval_blocks": 5040000,
        "halving": "Every 5,040,000 blocks (~4 years) since NU7. Last: "
                   "23 Nov 2024 (pre-NU7 terms). Next: ~Nov 2028, block "
                   "6,132,390 (~0.5208 -> ~0.2604 ZEC/block). Halving "
                   "calendar unchanged by NU7; dates are estimates.",
        "next_halving": {"block": 6132390, "approx_date": "2028-11",
                         "reward_after": 0.26041667},
        "kraken_pair": "XZECZUSD",
        "coingecko_id": "zcash",
        "hashrate_source": "Blockchair public /stats (difficulty, "
                           "converted via hashrate_from_difficulty, "
                           "Equihash 2**13)",
        "in_kraken_universe": True,
        "notes": "NU7 activated 6 Nov 2026 (block 3,543,405, ZIP 218): "
                 "block target 75 s -> 25 s, per-block subsidy 1.5625 -> "
                 "0.52083333 ZEC, daily issuance unchanged (~1,800 ZEC/day). "
                 "Of each block subsidy 80% goes to miners, 20% to funding "
                 "streams; the cost model uses total issuance. A funding "
                 "vote closing 30 Nov 2026 may change the split (NU7.1) — "
                 "not the issuance. ZEC emission is under active "
                 "governance review; treat the schedule as less certain "
                 "than BTC/LTC/BCH.",
    },
    "XMR": {
        "symbol": "XMR",
        "name": "Monero",
        "mineable": True,
        "algorithm": "RandomX (CPU)",
        "efficiency_j_per_hash": 7.0e-3,  # 7.0 J/kH, CPU-class
        "efficiency_note": "CPU-mining, Ryzen 9 7950X-class ~18 kH/s @ "
                           "~125 W; rough by nature — CPU fleets vary widely",
        "block_time_s": 120,
        "block_reward": 0.6,
        "halving_interval_blocks": None,
        "halving": "NONE — main emission ended Jun 2022; flat tail "
                   "emission of 0.6 XMR/block forever (~432 XMR/day).",
        "next_halving": None,
        "kraken_pair": "XXMRZUSD",
        "coingecko_id": "monero",
        "hashrate_source": "Blockchair public /stats (hashrate_24h)",
        "in_kraken_universe": True,
        "notes": "RandomX is ASIC-resistant by design, so the hardware "
                 "assumption is a CPU figure and the cost estimate is the "
                 "roughest of the six; treat it as an order-of-magnitude "
                 "reference, not a precise floor.",
    },
    "ETC": {
        "symbol": "ETC",
        "name": "Ethereum Classic",
        "mineable": True,
        "algorithm": "Ethash",
        "efficiency_j_per_hash": 0.6e-6,  # 0.6 J/MH, Bitmain E9 Pro
        "efficiency_note": "Bitmain E9 Pro-class, 3680 MH/s @ 2200 W; "
                           "GPU fleets are worse (~2 J/MH)",
        "block_time_s": 13.5,
        "block_reward": 1.6384,
        "halving_interval_blocks": None,
        "halving": "No halving — ECIP-1017: block reward falls 20% every "
                   "5,000,000 blocks. Last cut: ~Jun 2026 (2.048 -> 1.6384 "
                   "ETC). Next: ~2028 (1.6384 -> 1.31072 ETC). Date "
                   "approximate; schedule is in blocks, not calendar time.",
        "next_halving": {"block": None, "approx_date": "2028",
                         "reward_after": 1.31072,
                         "kind": "20% reduction (ECIP-1017)"},
        "kraken_pair": None,
        "coingecko_id": "ethereum-classic",
        "hashrate_source": "GAP — no free no-key API found (Blockchair "
                           "returns 404 for ethereum-classic). Stale "
                           "documented figure only: ~185 TH/s (K1Pool, "
                           "27 Nov 2026), labelled stale.",
        "in_kraken_universe": False,
        "stale_hashrate": 185e12,  # H/s; documented, NOT live — see above
        "stale_hashrate_asof": "2026-11-27",
        "notes": "NOT in the Kraken bot universe (no ETC pair traded); "
                 "profile included because the task names ETC, for "
                 "reference only. Price is taken from CoinGecko, not Kraken.",
    },
}

#: Coins the model does NOT apply to. ETH is the important one: proof
#: of stake since the Merge (Sep 2022) — there is no mining cost, and
#: forcing a number would be fiction. The rest are the other
#: non-mineable coins in the Kraken universe (checked 2026-11-28).
NOT_APPLICABLE = {
    "ETH": "Proof-of-stake since the Merge (Sep 2022) — no mining; "
           "the mining-cost model does not apply.",
    "SOL": "Proof-of-stake — no mining; the model does not apply.",
    "XRP": "Not mineable (pre-mined / consensus ledger) — the model "
           "does not apply.",
    "ADA": "Proof-of-stake — no mining; the model does not apply.",
    "LINK": "Not mineable (ERC-20 token) — the model does not apply.",
    "UNI": "Not mineable (ERC-20 token) — the model does not apply.",
    "TRX": "Delegated proof-of-stake — no mining; the model does not apply.",
    "XLM": "Not mineable (Stellar consensus) — the model does not apply.",
    "DOT": "Not mineable (not in universe; NPoS) — the model does not apply.",
    "AVAX": "Proof-of-stake — no mining; the model does not apply.",
    "NEAR": "Proof-of-stake — no mining; the model does not apply.",
    "SUI": "Delegated proof-of-stake — no mining; the model does not apply.",
    "TAO": "Delegated proof-of-stake (Bittensor) — no mining in the "
           "PoW sense; the model does not apply.",
    "HBAR": "Not mineable (hashgraph) — the model does not apply.",
    "ICP": "Not mineable — the model does not apply.",
    "AAVE": "Not mineable (ERC-20 token) — the model does not apply.",
    "CRV": "Not mineable (ERC-20 token) — the model does not apply.",
    "FET": "Not mineable (ERC-20 token) — the model does not apply.",
    "INJ": "Proof-of-stake — no mining; the model does not apply.",
    "QNT": "Not mineable (ERC-20 token) — the model does not apply.",
    "RENDER": "Not mineable (ERC-20 token) — the model does not apply.",
    "ONDO": "Not mineable (ERC-20 token) — the model does not apply.",
    "ENA": "Not mineable (ERC-20 token) — the model does not apply.",
    "PEPE": "Not mineable (ERC-20 token) — the model does not apply.",
    "PAXG": "Not mineable (gold-backed token) — the model does not apply.",
    "XAUT": "Not mineable (gold-backed token) — the model does not apply.",
    "BNB": "Not mineable by the bot (BNB Chain PoSA) — the model does not apply.",
}

# ---------------------------------------------------------------- core math


def production_cost(hashrate, efficiency_j_per_hash, block_time_s,
                    block_reward, elec_price):
    """Production cost per coin in USD.

    ``cost = (hashrate * efficiency * 86400 / 3.6e6 * elec_price)
             / ((86400 / block_time_s) * block_reward)``

    Units (see module docstring): hashrate [hash/s], efficiency
    [J/hash], block_time_s [s/block], block_reward [coins/block],
    elec_price [$/kWh] -> cost [$/coin]. All inputs must be positive;
    raises ``ValueError`` otherwise. Transaction fees are excluded
    (subsidy only), so true miner break-even is slightly below this.
    """
    for name, value in (
        ("hashrate", hashrate),
        ("efficiency_j_per_hash", efficiency_j_per_hash),
        ("block_time_s", block_time_s),
        ("block_reward", block_reward),
        ("elec_price", elec_price),
    ):
        if value is None or float(value) <= 0:
            raise ValueError("%s must be positive, got %r" % (name, value))
    # Power: [hash/s] x [J/hash] = [J/s = W]
    power_w = float(hashrate) * float(efficiency_j_per_hash)
    # Daily energy: [W] x [s/day] = [J/day]; / 3.6e6 [J/kWh] = [kWh/day]
    daily_energy_kwh = power_w * SECONDS_PER_DAY / JOULES_PER_KWH
    # Daily energy cost: [kWh/day] x [$/kWh] = [$/day]
    daily_cost_usd = daily_energy_kwh * float(elec_price)
    # Coins mined per day: [blocks/day] x [coins/block]
    blocks_per_day = SECONDS_PER_DAY / float(block_time_s)
    coins_per_day = blocks_per_day * float(block_reward)
    return daily_cost_usd / coins_per_day


def hashrate_from_difficulty(difficulty, block_time_s,
                             hashes_per_solution=2 ** 32):
    """Estimate network hashrate [hash/s] from difficulty.

    Expected hashes per block = difficulty x ``hashes_per_solution``;
    divide by the target block time. ``hashes_per_solution`` is 2**32
    for SHA-256 / Scrypt / Ethash-style difficulties and 2**13 for
    Equihash (Zcash). Raises ``ValueError`` on non-positive inputs.
    """
    if difficulty is None or float(difficulty) <= 0:
        raise ValueError("difficulty must be positive, got %r" % (difficulty,))
    if block_time_s is None or float(block_time_s) <= 0:
        raise ValueError("block_time_s must be positive, got %r" % (block_time_s,))
    return float(difficulty) * float(hashes_per_solution) / float(block_time_s)


def is_mineable(symbol):
    """True if the mining-cost model applies to ``symbol``."""
    return str(symbol).upper() in COIN_PROFILES


def coin_profile(symbol):
    """Return the mining profile dict for ``symbol`` (copy).

    For a mineable coin: hashrate source, efficiency, block time, block
    reward, halving info, notes. For a known non-mineable / PoS coin
    (e.g. ETH): ``{"symbol", "mineable": False, "applicable": False,
    "reason": ...}`` — never a faked cost. Raises ``ValueError`` for an
    unknown symbol.
    """
    sym = str(symbol).upper()
    if sym in COIN_PROFILES:
        profile = dict(COIN_PROFILES[sym])
        profile["applicable"] = True
        return profile
    if sym in NOT_APPLICABLE:
        return {
            "symbol": sym,
            "mineable": False,
            "applicable": False,
            "reason": NOT_APPLICABLE[sym],
        }
    raise ValueError("unknown symbol %r (known mineable: %s)"
                     % (symbol, sorted(COIN_PROFILES)))


# ---------------------------------------------------------------- fetching

def _http_get_json(url, timeout=20):
    """GET ``url`` and parse JSON. Returns (data, None) or (None, error)."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8")), None
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        return None, "%s: %s" % (type(exc).__name__, exc)


def fetch_network_stats(symbol):
    """Fetch live hashrate/difficulty for ``symbol`` (no key, no account).

    Returns a dict with ``ok``, ``symbol``, ``hashrate`` [hash/s],
    ``difficulty`` (where the source reports it), ``source``,
    ``fetched_at`` (UTC ISO string) and ``stale``. On failure returns
    ``ok: False`` with ``error`` — and, where a documented figure
    exists (ETC only), the stale figure is included with
    ``stale: True`` so callers can use it only if they say so.
    Non-mineable symbols return ``ok: False`` with ``applicable: False``.
    """
    sym = str(symbol).upper()
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    if sym not in COIN_PROFILES:
        reason = NOT_APPLICABLE.get(sym, "unknown symbol %r" % (symbol,))
        return {"ok": False, "symbol": sym, "applicable": False,
                "hashrate": None, "difficulty": None, "source": None,
                "fetched_at": now, "stale": False, "error": reason}
    profile = COIN_PROFILES[sym]

    # ETC: no free no-key API exists — documented gap, stale figure only.
    if sym == "ETC":
        return {"ok": True, "symbol": sym,
                "hashrate": profile["stale_hashrate"],
                "difficulty": None,
                "source": "STALE documented figure — K1Pool, "
                          + profile["stale_hashrate_asof"]
                          + " (no free no-key API found)",
                "fetched_at": now, "stale": True, "error": None,
                "gap": "No free no-key ETC hashrate API found "
                       "(Blockchair returns 404 for ethereum-classic; "
                       "CoinWarz/K1Pool publish it only as web pages). "
                       "Hashrate shown is a documented figure, not live."}

    if sym == "BTC":
        data, err = _http_get_json(
            "https://mempool.space/api/v1/mining/hashrate/3d")
        if err or not data or "currentHashrate" not in data:
            return {"ok": False, "symbol": sym, "hashrate": None,
                    "difficulty": data.get("currentDifficulty")
                    if data else None,
                    "source": "mempool.space",
                    "fetched_at": now, "stale": False,
                    "error": err or "unexpected mempool.space response"}
        return {"ok": True, "symbol": sym,
                "hashrate": float(data["currentHashrate"]),
                "difficulty": float(data["currentDifficulty"]),
                "source": "mempool.space /api/v1/mining/hashrate/3d",
                "fetched_at": now, "stale": False, "error": None}

    if sym == "LTC":
        data, err = _http_get_json(
            "https://litecoinspace.org/api/v1/mining/hashrate/3d")
        if err or not data or "currentHashrate" not in data:
            return {"ok": False, "symbol": sym, "hashrate": None,
                    "difficulty": data.get("currentDifficulty")
                    if data else None,
                    "source": "litecoinspace.org",
                    "fetched_at": now, "stale": False,
                    "error": err or "unexpected litecoinspace response"}
        return {"ok": True, "symbol": sym,
                "hashrate": float(data["currentHashrate"]),
                "difficulty": float(data["currentDifficulty"]),
                "source": "litecoinspace.org /api/v1/mining/hashrate/3d",
                "fetched_at": now, "stale": False, "error": None}

    # BCH / DOGE / ZEC / XMR via Blockchair public /stats (no key).
    data, err = _http_get_json(
        "https://api.blockchair.com/%s/stats" % _blockchair_slug(sym))
    if err or not data or "data" not in data:
        return {"ok": False, "symbol": sym, "hashrate": None,
                "difficulty": None,
                "source": "api.blockchair.com/%s/stats"
                          % _blockchair_slug(sym),
                "fetched_at": now, "stale": False,
                "error": err or "unexpected Blockchair response"}
    block = data["data"]
    difficulty = block.get("difficulty")
    hashrate = block.get("hashrate_24h")
    if hashrate is not None:
        hashrate = float(hashrate)
    elif difficulty is not None:
        # DOGE (Scrypt) and ZEC (Equihash): derive from difficulty.
        per_solution = 2 ** 13 if sym == "ZEC" else 2 ** 32
        hashrate = hashrate_from_difficulty(
            difficulty, profile["block_time_s"], per_solution)
    return {"ok": True, "symbol": sym, "hashrate": hashrate,
            "difficulty": float(difficulty) if difficulty is not None else None,
            "source": "api.blockchair.com/%s/stats" % _blockchair_slug(sym),
            "fetched_at": now, "stale": False, "error": None}


def _blockchair_slug(symbol):
    return {"BCH": "bitcoin-cash", "DOGE": "dogecoin", "ZEC": "zcash",
            "XMR": "monero"}.get(symbol, symbol.lower())


_KRAKEN_PAIRS = {sym: COIN_PROFILES[sym]["kraken_pair"]
                 for sym in COIN_PROFILES
                 if COIN_PROFILES[sym].get("kraken_pair")}


def fetch_price_usd(symbol):
    """Fetch the current USD price for ``symbol`` (no key).

    Kraken public Ticker first; CoinGecko free simple-price API as
    fallback. Returns ``{"ok", "symbol", "price", "source",
    "fetched_at", "error"}``; never raises.
    """
    sym = str(symbol).upper()
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    if sym in _KRAKEN_PAIRS:
        pair = _KRAKEN_PAIRS[sym]
        data, err = _http_get_json(
            "https://api.kraken.com/0/public/Ticker?pair=" + pair)
        try:
            price = float(data["result"][pair]["c"][0])
            return {"ok": True, "symbol": sym, "price": price,
                    "source": "Kraken public Ticker (%s)" % pair,
                    "fetched_at": now, "error": None}
        except (TypeError, KeyError, IndexError, ValueError):
            err = err or "unexpected Kraken Ticker response"
    else:
        err = None
    cg_id = COIN_PROFILES.get(sym, {}).get("coingecko_id")
    if cg_id is None:
        cg_id = sym.lower()
    data, cg_err = _http_get_json(
        "https://api.coingecko.com/api/v3/simple/price?ids=%s"
        "&vs_currencies=usd" % urllib.parse.quote(cg_id))
    try:
        price = float(data[cg_id]["usd"])
        return {"ok": True, "symbol": sym, "price": price,
                "source": "CoinGecko free simple-price API",
                "fetched_at": now, "error": None}
    except (TypeError, KeyError, ValueError):
        return {"ok": False, "symbol": sym, "price": None,
                "source": "Kraken public Ticker, then CoinGecko",
                "fetched_at": now,
                "error": cg_err or err or "price fetch failed"}


# ---------------------------------------------------------------- valuation


def fair_value(symbol, elec_prices=ELEC_SCENARIOS, stats=None, price=None):
    """Cost-based fair value for ``symbol`` under each electricity price.

    ``stats`` may be a :func:`fetch_network_stats` result (fetched live
    if omitted); ``price`` may be a USD price (fetched live if omitted).
    Returns ``{"symbol", "applicable", "cost_by_scenario" {elec: $/coin},
    "price", "price_cost_ratio" {elec: price/cost}, "reference_elec_price",
    "reference_cost", "reference_ratio", "signal", "signal_label",
    "hashrate", "hashrate_source", "hashrate_stale", "price_source"}``.

    For a PoS / non-mineable coin returns ``{"symbol", "applicable":
    False, "reason": ...}`` — no number is forced. For merged-mined
    LTC/DOGE the standalone cost charges the full shared energy cost to
    one coin (an upper bound); see :func:`merged_mining_value` for the
    revenue-share allocation, which is the correct figure for those two.
    """
    sym = str(symbol).upper()
    if sym not in COIN_PROFILES:
        reason = NOT_APPLICABLE.get(sym, "unknown symbol %r" % (symbol,))
        return {"symbol": sym, "applicable": False, "reason": reason}
    profile = COIN_PROFILES[sym]

    if stats is None:
        stats = fetch_network_stats(sym)
    if price is None:
        fetched = fetch_price_usd(sym)
        price = fetched["price"] if fetched["ok"] else None
        price_source = fetched["source"] if fetched["ok"] else fetched["error"]
    else:
        price_source = "supplied by caller"

    hashrate = stats.get("hashrate") if isinstance(stats, dict) else None
    if hashrate is None:
        return {"symbol": sym, "applicable": True,
                "cost_by_scenario": None, "price": price,
                "price_cost_ratio": None,
                "error": "no hashrate available: %s"
                         % (stats.get("error") if isinstance(stats, dict)
                            else "no stats"),
                "hashrate": None,
                "hashrate_source": stats.get("source")
                if isinstance(stats, dict) else None,
                "hashrate_stale": bool(stats.get("stale"))
                if isinstance(stats, dict) else False,
                "price_source": price_source}
    costs = {}
    for elec in elec_prices:
        costs[float(elec)] = production_cost(
            hashrate, profile["efficiency_j_per_hash"],
            profile["block_time_s"], profile["block_reward"], float(elec))
    ref = REFERENCE_ELEC_PRICE
    if ref not in costs:
        costs[ref] = production_cost(
            hashrate, profile["efficiency_j_per_hash"],
            profile["block_time_s"], profile["block_reward"], ref)
    ratios = None
    ref_ratio = None
    signal = 0
    if price is not None:
        ratios = {elec: price / cost for elec, cost in costs.items()}
        ref_ratio = ratios[ref]
        signal = valuation_signal(price, costs[ref])
    return {
        "symbol": sym,
        "applicable": True,
        "cost_by_scenario": costs,
        "price": price,
        "price_cost_ratio": ratios,
        "reference_elec_price": ref,
        "reference_cost": costs[ref],
        "reference_ratio": ref_ratio,
        "signal": signal,
        "signal_label": _signal_label(signal),
        "hashrate": hashrate,
        "hashrate_source": stats.get("source"),
        "hashrate_stale": bool(stats.get("stale")),
        "price_source": price_source,
        "merged_mining": profile.get("merged_mining"),
    }


def merged_mining_value(elec_prices=ELEC_SCENARIOS, ltc_stats=None,
                        doge_stats=None, ltc_price=None, doge_price=None):
    """Revenue-share allocated production cost for merged-mined LTC+DOGE.

    LTC and DOGE share one Scrypt hashrate, so the daily energy cost of
    that hashrate is split between the two coins in proportion to each
    coin's share of daily mining revenue (coins/day x price). The
    allocated cost per coin is then ``share x daily_energy_cost /
    coins_per_day``. By construction both coins end up with the same
    price/cost ratio — the ratio of the *combined* operation — which is
    the honest statement: the pair is jointly above or below cost.
    Returns a dict with the combined figures and per-coin allocations,
    or ``{"applicable": False, "error": ...}`` if inputs are missing.
    """
    if ltc_stats is None:
        ltc_stats = fetch_network_stats("LTC")
    if doge_stats is None:
        doge_stats = fetch_network_stats("DOGE")
    if ltc_price is None:
        fetched = fetch_price_usd("LTC")
        ltc_price = fetched["price"] if fetched["ok"] else None
    if doge_price is None:
        fetched = fetch_price_usd("DOGE")
        doge_price = fetched["price"] if fetched["ok"] else None
    ltc_hr = ltc_stats.get("hashrate") if isinstance(ltc_stats, dict) else None
    if ltc_hr is None or ltc_price is None or doge_price is None:
        return {"applicable": False,
                "error": "merged-mining valuation needs LTC hashrate and "
                         "both prices; got hashrate=%r ltc_price=%r "
                         "doge_price=%r" % (ltc_hr, ltc_price, doge_price)}
    ltc = COIN_PROFILES["LTC"]
    doge = COIN_PROFILES["DOGE"]
    ltc_per_day = SECONDS_PER_DAY / ltc["block_time_s"] * ltc["block_reward"]
    doge_per_day = (SECONDS_PER_DAY / doge["block_time_s"]
                    * doge["block_reward"])
    ltc_rev = ltc_per_day * ltc_price
    doge_rev = doge_per_day * doge_price
    total_rev = ltc_rev + doge_rev
    out = {"applicable": True, "hashrate": ltc_hr,
           "hashrate_source": ltc_stats.get("source"),
           "ltc_price": ltc_price, "doge_price": doge_price,
           "ltc_coins_per_day": ltc_per_day,
           "doge_coins_per_day": doge_per_day,
           "ltc_revenue_share": ltc_rev / total_rev,
           "doge_revenue_share": doge_rev / total_rev,
           "cost_by_scenario": {}, "ratio_by_scenario": {}}
    for elec in elec_prices:
        elec = float(elec)
        power_w = ltc_hr * ltc["efficiency_j_per_hash"]
        daily_cost = (power_w * SECONDS_PER_DAY / JOULES_PER_KWH * elec)
        out["cost_by_scenario"][elec] = {
            "combined_daily_energy_cost_usd": daily_cost,
            "LTC": ltc_rev / total_rev * daily_cost / ltc_per_day,
            "DOGE": doge_rev / total_rev * daily_cost / doge_per_day,
        }
        out["ratio_by_scenario"][elec] = {
            "combined": total_rev / daily_cost,
            "LTC": ltc_price / out["cost_by_scenario"][elec]["LTC"],
            "DOGE": doge_price / out["cost_by_scenario"][elec]["DOGE"],
        }
    ref = REFERENCE_ELEC_PRICE
    out["reference_elec_price"] = ref
    if ref in out["cost_by_scenario"]:
        out["reference_cost"] = out["cost_by_scenario"][ref]
        out["reference_ratio"] = out["ratio_by_scenario"][ref]["combined"]
        # Combined revenue vs combined daily energy cost is exactly the
        # combined price/cost ratio test.
        out["signal"] = valuation_signal(
            total_rev,
            out["cost_by_scenario"][ref]["combined_daily_energy_cost_usd"])
    else:
        out["reference_cost"] = None
        out["reference_ratio"] = None
        out["signal"] = 0
    out["signal_label"] = _signal_label(out["signal"])
    return out


# ---------------------------------------------------------------- signals


def _signal_label(signal):
    return {1: "long-bias (price at/below production cost)",
            0: "neutral (price above cost, below caution)",
            -1: "caution (price far above production cost)"}.get(signal, "unknown")


def valuation_signal(price, cost, buy_below=DEFAULT_BUY_BELOW,
                     caution_above=DEFAULT_CAUTION_ABOVE):
    """Scalar valuation signal: +1 / 0 / -1 from price vs production cost.

    ``+1`` (long-bias) when ``price <= buy_below * cost`` — the coin
    trades at or below what it costs to mint. ``-1`` (caution) when
    ``price >= caution_above * cost`` — price is far above cost and
    margins are fat. ``0`` neutral in between. Returns ``0`` when the
    cost is missing or non-positive (never invent a signal from no data).
    """
    if price is None or cost is None:
        return 0
    try:
        price = float(price)
        cost = float(cost)
    except (TypeError, ValueError):
        return 0
    if cost <= 0:
        return 0
    if price <= buy_below * cost:
        return 1
    if price >= caution_above * cost:
        return -1
    return 0


def valuation_strategy(symbol, elec_price=REFERENCE_ELEC_PRICE,
                       buy_below=DEFAULT_BUY_BELOW,
                       caution_above=DEFAULT_CAUTION_ABOVE, cost=None):
    """Strategy factory in the ``strategies.py`` pattern.

    Returns ``generate_signals(ohlc, cost_series=None)`` — the desired
    position per bar (``+1`` long-bias, ``-1`` caution, ``0`` neutral),
    same length as ``close``, no look-ahead (bar ``i`` uses only the
    close at ``i`` and the cost at ``i``).

    The production cost is a slow-moving fundamental, not a per-bar
    price: by default it is a single fixed cost computed from the
    coin's profile and its documented (stale-or-live) hashrate, so the
    strategy is deterministic and backtestable with no network access.
    Pass ``cost=`` to override it (e.g. a cost computed from live
    stats), or pass a per-bar ``cost_series`` list to
    ``generate_signals`` (e.g. a daily-refreshed cost) — the series
    wins when given. This is a buy-and-hold / position-class signal:
    it is meant to be combined with trend/mean-reversion strategies and
    passed through the false-positive gate, never traded standalone on
    short horizons.
    """
    sym = str(symbol).upper()
    profile = coin_profile(sym)
    if not profile.get("applicable", False):
        raise ValueError("valuation_strategy: %s — %s"
                         % (sym, profile.get("reason", "not applicable")))
    if cost is None:
        stats = fetch_network_stats(sym)
        if stats.get("hashrate") is None:
            raise ValueError("valuation_strategy: no hashrate available "
                             "for %s: %s" % (sym, stats.get("error")))
        cost = production_cost(
            stats["hashrate"], profile["efficiency_j_per_hash"],
            profile["block_time_s"], profile["block_reward"],
            float(elec_price))

    def generate_signals(ohlc, cost_series=None):
        try:
            closes = [float(c) for c in ohlc["close"]]
        except (KeyError, TypeError):
            raise ValueError("ohlc must be a dict with a 'close' list")
        if not closes:
            raise ValueError("ohlc['close'] is empty")
        out = [0] * len(closes)
        for i, close in enumerate(closes):
            bar_cost = cost
            if cost_series is not None:
                try:
                    bar_cost = cost_series[i]
                except (IndexError, TypeError):
                    bar_cost = cost
            out[i] = valuation_signal(close, bar_cost, buy_below,
                                      caution_above)
        return out

    generate_signals.factory = "valuation_" + sym.lower()
    generate_signals.params = {"symbol": sym, "elec_price": elec_price,
                               "buy_below": buy_below,
                               "caution_above": caution_above,
                               "cost": cost}
    return generate_signals


def register_valuation_strategies(registry):
    """Register valuation factories on a strategy ``registry`` dict.

    Adds ``"valuation"`` (generic factory; pass ``symbol=``) plus one
    per-symbol factory (``"valuation_btc"``, ``"valuation_ltc"``, ...).
    Follows the ``strategies.REGISTRY`` pattern — factories take keyword
    parameters and return a ``generate_signals(ohlc)`` callable — so the
    evolve loops can treat valuation like any other strategy family and
    run it through the false-positive gate. Returns the list of names
    added. Does not import ``strategies`` (no import cycle); the wiring
    agent calls this with ``strategies.REGISTRY``.
    """
    added = []

    def _generic(symbol, **kwargs):
        return valuation_strategy(symbol, **kwargs)

    registry["valuation"] = _generic
    added.append("valuation")
    for sym in sorted(COIN_PROFILES):
        name = "valuation_" + sym.lower()

        def _bound(sym=sym, **kwargs):
            return valuation_strategy(sym, **kwargs)

        registry[name] = _bound
        added.append(name)
    return added
