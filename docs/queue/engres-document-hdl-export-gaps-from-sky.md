# Engres Document Hdl Export Gaps From Sky

<!-- drafted by the CIOS dev queue (job #16156, model tier large); merged on green CI, reported -->
## ENGRES: Document HDL export gaps from Skynet floating point reports

Skynet floating point reports in kernel/skynet_fp.c and kernel/evolve.c produce fixed-point fitness values and diversity penalties. These outputs lack direct paths to HDL export formats required for downstream verification. Current code in kernel/engres.c performs only a basic dimensional check without conversion logic or test coverage for export steps.

Gaps include missing handling for uint32_t equality results, absence of sequence number integration from eventfd, and no linkage to paper-only Monte Carlo stubs in kernel/cios_monte_carlo.c. No existing tests exercise export under regime switch conditions from kernel/regime_switch.c or walkforward anchors.

Planned closure adds real conversion routines that operate on observed ring buffers and fitness weights. Changes must pass host gate checks and CI runs on t3.micro limits. All work remains restricted to paper or testnet contexts with no live deployment paths. Evidence will consist of failing test output prior to the update followed by passing results and an applied unified diff.
