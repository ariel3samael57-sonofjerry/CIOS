## Kraken fitness ablation on weighting terms

Study varies term weights in paper-only fitness for Kraken scheduler.
Baseline uses equal weights. Ablate each term singly, record delta in
success rate on logged outcomes. Target: isolate dominant term without
mainnet, keys, or live orders. All runs use test_vectors set. Record
raw scores, no secrets. CI must stay green. Host gate required before
merge.
