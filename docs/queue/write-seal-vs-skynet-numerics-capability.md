# Write Seal Vs Skynet Numerics Capability

<!-- drafted by the CIOS dev queue (job #3477, model tier large); merged on green CI, reported -->
## SEAL versus Skynet Numerics Capability Comparison

SEAL and Skynet deliver separate numerical processing paths inside CIOS for research slices that inform ENGRES decisions. SEAL centers on compact arithmetic layers suited to evolve mutation and fitness weighting. Skynet spreads computation across Monte Carlo runs and risk models while staying within paper or testnet bounds.

SEAL records stronger results on test vector tasks and maintains lower overhead during sequence based event handling. Skynet records higher milestone scores on BORG, M9, and M10 tracks and supports broader Calmar and Kelly style calculations. Both avoid live orders or external keys.

Capability gaps surface in buffer cache coordination and observation ring management. SEAL favors direct linked list memory tracking. Skynet extends to multi subscriber eventfd patterns. Choice between the two follows documented scheduler scores rather than runtime preference. Paper backtests remain the sole validation route for either path.
