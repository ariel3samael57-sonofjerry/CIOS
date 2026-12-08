# Draft Gap Report For Missing Hdl Primiti

<!-- drafted by the CIOS dev queue (job #4239, model tier large); merged on green CI, reported -->
## Draft gap report for missing HDL primitives in SEAL

The CIOS kernel sources under kernel/ consist solely of freestanding C11 files with no hardware description language entries present. EDA tooling records gaps in SEAL for register transfer level primitives required to model devices referenced in kernel/ahci.c, kernel/nvme.c, kernel/virtio_blk.c and kernel/e1000e.c. Existing components such as kernel/vmm.c, kernel/pmm.c and kernel/ioapic.c supply only software abstractions without matching HDL modules for synthesis or formal checks. The absence affects portable driver paths across x86_64, aarch64 and riscv64 targets. Paper-only constraints limit scope to documentation updates and build-system extensions that remain additive. Model fallback ordering gemini then groq then openrouter then local supports continued analysis while respecting load limits on t3.micro instances. The report identifies these omissions to direct minimal future work.
