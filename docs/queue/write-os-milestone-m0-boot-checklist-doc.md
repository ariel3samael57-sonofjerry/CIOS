# Write Os Milestone M0 Boot Checklist Doc

<!-- drafted by the CIOS dev queue (job #14697, model tier large); merged on green CI, reported -->
## OS Milestone M0 Boot Checklist

M0 marks the first verified boot of the CIOS kernel on x86_64 under QEMU. The checklist requires a minimal freestanding C11 entry point that sets up the GDT, IDT, and a basic console via VGA text mode. All steps remain paper or testnet only. No mainnet, wallets, keys, or live services are permitted at any stage.

The process begins with multiboot2 header validation followed by early memory map parsing. CPUID detection confirms long mode support before page tables are installed. A simple heap allocator and panic handler must be present and reachable. Console output confirms each stage without relying on external tools.

Acceptance demands real logic in kernel/boot and kernel/console rather than stubs or comments. Tests must fail before the change and pass after. Host gate checks plus CI must both report green. Evidence consists of captured test output and the exact unified diff that produced the result. Fallback model chain is cios-model then gemini, groq, openrouter, then local. Every token earns its place; the document stays within bounds and uses only plain ASCII punctuation.
