## Stale Source and Estimate Flag Rules

This document defines the classification rules for income dashboard sources. Each source must be labeled as fresh, stale, final, or unverified. Estimates must never be presented as measured values.

### Classification Rules

1. Fresh: Source data is less than 24 hours old and verified against a primary ledger.
2. Stale: Source data is between 24 and 72 hours old. Display a warning icon.
3. Final: Source data is older than 72 hours but marked as immutable or closed.
4. Unverified: Source data lacks a verified timestamp or primary ledger confirmation.

### Terminated Source Handling

Sources that have been terminated or deprecated must be flagged as final. They should not be included in active income calculations but must remain visible for audit purposes.

### Estimate Labeling

Any value derived from interpolation, projection, or incomplete data must be labeled as an estimate. Estimates must be visually distinct from measured values and excluded from total income calculations unless explicitly included.

### Paper Versus Real Separation

Paper trading data and real trading data must be strictly separated. Paper data must be labeled as paper and excluded from real income reports. Real data must never be mixed with paper data in any calculation.

### Applied Table

| Source | Type | Verified Date | Classification |
|--------|------|---------------|----------------|
| Mainnet Wallet A | Real | 2026-12-30 | Fresh |
| Testnet Wallet B | Paper | 2026-12-29 | Stale |
| Exchange C | Real | 2026-12-25 | Final |
| DEX D | Real | 2026-12-20 | Unverified |
| Staking Pool E | Real | 2026-12-15 | Final |

### Verification Requirements

Each source must have a verified date recorded in the system. If a source lacks a verified date, it must be classified as unverified. Verified dates must be in ISO 8601 format.

### Audit Trail

All classification changes must be logged with the timestamp, previous classification, new classification, and the reason for the change. This audit trail must be immutable and retained for at least one year.

### Compliance

This document is part of the CIOS kernel and must be followed by all dashboard implementations. Deviations require explicit approval from the CIOS team and must be documented in the change log.
