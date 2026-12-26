"""Order submission. Acknowledgements are never treated as fills."""

from __future__ import annotations

import uuid


class Execution:
    def __init__(self, api, c, j, execute_orders=False):
        self.api = api
        self.c = c
        self.j = j
        self.execute_orders = bool(execute_orders)
        # cl_ord_id -> last state, used so a retry cannot place a second live order.
        self._intents = {}

    def buy(self, pair, qty, cl_ord_id=None):
        cid = cl_ord_id or ("KAI-" + uuid.uuid4().hex[:24])
        prior = self._intents.get(cid)
        if prior and prior.get("state") in {"SUBMITTED", "FILLED", "PAPER_FILLED"}:
            self.j.event("ORDER_IDEMPOTENT_SKIP", pair=pair, qty=qty, cl_ord_id=cid, state=prior["state"])
            return dict(prior)
        self.j.event("ORDER_INTENT", pair=pair, qty=qty, cl_ord_id=cid)
        # Paper / shadow path: never call AddOrder. Used unless Ariel enables
        # EXECUTE_ORDERS on top of LIVE_TRADING.
        if (not self.c.live) or (not self.execute_orders):
            rec = {"state": "PAPER_FILLED", "cl_ord_id": cid, "pair": pair, "qty": qty}
            self._intents[cid] = rec
            self.j.event("PAPER_FILL", pair=pair, qty=qty, cl_ord_id=cid)
            return rec
        r = self.api.private(
            "AddOrder",
            {
                "pair": pair,
                "type": "buy",
                "ordertype": "market",
                "volume": f"{qty:.8f}",
                "cl_ord_id": cid,
            },
        )
        rec = {"state": "SUBMITTED", "cl_ord_id": cid, "pair": pair, "qty": qty}
        # Store only a txid if present; do not keep the raw payload (may be large).
        if isinstance(r, dict) and r.get("txid"):
            rec["txid"] = r.get("txid")
        self._intents[cid] = rec
        self.j.event("SUBMITTED", pair=pair, qty=qty, cl_ord_id=cid)
        # Critical: submission acknowledgement is NOT a fill.
        return rec
