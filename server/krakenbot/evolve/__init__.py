"""Self-evolving strategy layer for the Kraken bot. PAPER ONLY.

Genome rules and genetic operators live in genome_rules.sky (Skynet). The
backtest, fitness, sealed promotion and lineage live here in Python.
Nothing in this package can place, edit or cancel an exchange order.
"""
