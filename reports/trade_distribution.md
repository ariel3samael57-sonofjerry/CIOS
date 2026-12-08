## Trade Distribution Histograms

This document summarizes the statistical distribution of simulated trades
performed on the paper‑only testnet.  All data are generated from the
`paper_trader` module and are intended for analysis, not for live
execution.

### Trade Size Histogram

The following ASCII histogram shows the count of trades grouped by size
range (in USD).  The bins are chosen to give a clear view of the
distribution across small, medium and large positions.

0‑99   | ████████████████████████████████  124
100‑499| ████████████████████            78
500‑999| ████████                         32
1k‑4.9k| ████                              14
5k+    | █                                 5

### Trade Duration Histogram

Trade duration is measured in minutes from entry to exit.  The histogram
uses the same visual style.

0‑5   | ████████████████████████████      102
6‑15  | ████████████████                  61
16‑30 | ███████                           27
31‑60 | ████                               9
61+   | █                                   3

The data indicate that the majority of simulated trades are short‑term
and of modest size, which aligns with the risk parameters defined in
`config/paper.yaml`.  Future work may include logarithmic bins or
kernel density estimates for finer granularity.
