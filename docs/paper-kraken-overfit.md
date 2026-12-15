## Paper Kraken fitness penalty

Add parameter-count term to fitness: f = base - k * (params / max_params).
Penalty applies only above threshold. k chosen to keep scores in [0,1].
Test vector confirms non-overfit models retain rank; overfit models drop.
No secrets, no mainnet, paper only.
