# Write Gap Report Template For Cios Engin

<!-- drafted by the CIOS dev queue (job #3099, model tier large); merged on green CI, reported -->
## Write gap report template for CIOS engineering apps

This research tooling document supports the ENGRES workflow for CIOS engineering applications. It guides creation of gap reports that identify missing coverage across kernel sources in version 0.99.0. Reports focus on areas such as driver completeness, memory management, networking stacks, and filesystem implementations listed in the source tree. All analysis remains restricted to paper or testnet environments with no mainnet activity, real wallets, keys, or live operations permitted.

The template requires use of the cios-model through a fallback chain that begins with gemini, proceeds to groq, then openrouter, and ends with local execution when prior options are unavailable. Each report must open with a clear heading, remain between 120 and 300 words, employ plain ASCII punctuation, and contain no code fences. Content stays factual and concise while shaping plans around established development practices that favor minimal diffs, green CI merges, and additive changes only.

Gap reports list specific source files examined, note observed shortfalls in functionality or testing, and propose targeted next steps without introducing secrets or external dependencies. They prioritize mid-remote tooling paths over rushed local alternatives when prior outputs indicate quality shortfalls. This structure ensures consistent, reusable documentation that advances CIOS kernel refinement in controlled settings.

<!-- drafted by the CIOS dev queue (job #4186, model tier large); merged on green CI, reported -->
## Write gap-report template for CIOS engineering applications

This template defines the standard format for gap reports in all ENGRES applications on CIOS version 0.99.0. Reports identify missing coverage in kernel sources under kernel/ such as a11y.c, acpi.c, agent.c, arp.c, bcache.c, block.c, cc.c, console.c, cpu.c, dhcp.c, diskfs.c, evolve.c, ext2.c, fat.c, fd.c, gui.c, heap.c, ipv4.c, journal.c, kernel.c, learn.c, net.c, nvme.c, pci.c, pmm.c, proc.c, sched.c, shell.c, socket.c, syscall.c, tcp.c, udp.c, vfs.c, virtio_blk.c, virtio_net.c, vmm.c and related modules. Each report lists gaps by file and line count, notes test outcomes from logged job results, and proposes minimal additive changes only. All work remains on paper or testnet. No mainnet activity, real wallets, keys or live orders are permitted. Generation uses cios-model with the fallback sequence gemini then groq then openrouter then local. Reports stay between 120 and 300 words, begin with a level-two heading, employ plain ASCII punctuation and contain no code fences. They record only verified facts from the source tree and scheduler scores. The format supports repeatable application across doc, code and smart-contract kinds while respecting load limits on t3.micro instances.
