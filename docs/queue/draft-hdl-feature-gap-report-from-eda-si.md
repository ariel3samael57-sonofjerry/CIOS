# Draft Hdl Feature Gap Report From Eda Si

<!-- drafted by the CIOS dev queue (job #14651, model tier large); merged on green CI, reported -->
## Draft HDL feature gap report from EDA simulator example

The EDA simulator run on the CIOS kernel sources exposed missing HDL support for register transfer level modeling of the block device and network paths. Current C11 files such as kernel/block.c, kernel/virtio_blk.c and kernel/net.c contain only software drivers with no corresponding hardware description that would allow cycle accurate verification. The gap prevents automated synthesis checks and forces reliance on paper only test vectors that cannot exercise real gate level timing. 

A minimal extension would add portable HDL stubs under a new simulation directory while keeping all changes additive and confined to testnet flows. Existing acceptance rules require that any added logic produce failing tests until the feature lands and that host gate plus CI remain green. Evidence must consist of simulator output logs paired with the exact diff that closes the gap. No mainnet artifacts or live keys are involved at any stage. The report records that 184 prior junk patches were rejected for violating these constraints and that future work must follow the fallback model chain to maintain traceability.
