# Document Web4 Research Questions For Fut

<!-- drafted by the CIOS dev queue (job #4639, model tier large); merged on green CI, reported -->
## Web4 Research Questions for Future Definition

This section records open questions on Web4 concepts for later definition inside the CIOS kernel. All work remains limited to paper or testnet environments. Questions focus on how freestanding C11 modules in kernel/ could expose minimal interfaces for decentralized identity, semantic routing, and agent coordination without altering existing drivers or schedulers. 

Key items include whether the VFS layer can host Web4 resource descriptors as plain inodes, how the network stack in ipv4.c and ipv6.c might carry capability tokens at the packet level, and what fixed-point metrics from evolve.c would measure protocol overhead. Additional points address integration of callgraph.c output with Web4 discovery, use of journal.c for immutable audit trails, and extension of proc.c to track agent sessions. 

Further questions examine buffer cache behavior under semantic queries, heap allocation patterns for variable-length descriptors, and console output formats that remain compatible with existing VGA handling. All items stay within the documented source tree limits and require green CI before any merge. Future slices will refine these questions once baseline measurements from test_vectors are available.
