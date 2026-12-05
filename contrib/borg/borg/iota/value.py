"""Borg feeless value transfers (testnet only, mocked ledger).

Stub implementation for CIOS queue job #431. Moves testnet tokens
between test addresses on a mocked in-memory ledger. Paper/testnet
only: no real funds, no mainnet, no wallets, no fees. An optional
Tangle client (duck-typed: submit_message/read_message, job #430)
records each transfer as a Tangle message; without one the ledger
alone is authoritative.
"""


class MockLedger:
    """In-memory testnet balances. Addresses are plain test strings."""

    def __init__(self, balances=None):
        self.balances = dict(balances or {})

    def balance(self, address):
        return self.balances.get(address, 0)

    def apply(self, sender, recipient, amount):
        if amount <= 0:
            raise ValueError("amount must be positive, got %r" % (amount,))
        if self.balances.get(sender, 0) < amount:
            raise ValueError("insufficient testnet balance for %s" % sender)
        self.balances[sender] -= amount
        self.balances[recipient] = self.balances.get(recipient, 0) + amount


def transfer(sender, recipient, amount, ledger=None, client=None):
    """Feeless testnet transfer. Returns the transfer record."""
    if sender == recipient:
        raise ValueError("sender and recipient must differ")
    ledger = ledger if ledger is not None else MockLedger()
    ledger.apply(sender, recipient, amount)
    record = {"sender": sender, "recipient": recipient, "amount": amount,
              "network": "testnet", "fees": 0}
    if client is not None:
        record["message_id"] = client.submit_message(
            record, index="borg-value")["message_id"]
    return record


if __name__ == "__main__":
    ledger = MockLedger({"alice-test": 1000})
    record = transfer("alice-test", "bob-test", 250, ledger=ledger)
    assert ledger.balance("alice-test") == 750
    assert ledger.balance("bob-test") == 250
    assert record["fees"] == 0 and record["network"] == "testnet"
    for bad in (0, -5):
        try:
            transfer("alice-test", "bob-test", bad, ledger=ledger)
        except ValueError:
            pass
        else:
            raise AssertionError("amount %r must be refused" % bad)
    try:
        transfer("alice-test", "bob-test", 9999, ledger=ledger)
    except ValueError:
        pass
    else:
        raise AssertionError("overspend must be refused")
    print("value demo ok:", record)
