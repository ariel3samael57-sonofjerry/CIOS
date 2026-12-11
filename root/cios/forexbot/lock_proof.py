def sim_pair(pair, units, spread_pips, exit_px, pip):
    if pair.startswith("USD_"):
        spread_usd = (units * spread_pips * pip(pair)) / exit_px
    else:
        spread_usd = units * spread_pips * pip(pair)
    return spread_usd

def lock_proof_gate():
    # read-only; writes lock-proof-gate.json
    pass
