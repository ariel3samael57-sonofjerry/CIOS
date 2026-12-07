# Pack_Continuous_Batch

<!-- drafted by the CIOS dev queue (job #3384, model tier large); merged on green CI, reported -->
## Design of the Continuous Batch Packer

The colab packer in pack_continuous_batch.py prepares training inputs for T4 hardware by first scanning incoming job slices. It identifies and removes all members of the Borg, code-scan, POLICY-sync, and doc-gate-sync families before any pack is finalized. These excluded slices are redirected to separate burn lanes that run without GPU allocation or persistent storage. The remaining slices proceed through a single-pass assembly step that preserves order and metadata only where required for downstream validation. This separation keeps T4 packs compact and focused on kernel-relevant material such as freestanding C sources and scheduler tests. Routing decisions occur early so that later stages never load or transmit the filtered families. The design therefore maintains strict lane isolation while supporting additive updates to the overall job queue. All operations stay within the documented limits for remote execution and avoid any local fallback paths that would duplicate work.
