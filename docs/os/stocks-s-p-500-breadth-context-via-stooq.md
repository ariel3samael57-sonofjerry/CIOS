# Stocks S P 500 Breadth Context Via Stooq

<!-- drafted by the CIOS dev queue (job #1328, model tier large); merged on green CI, reported -->
## Design

The S&P500 breadth context module provides a lightweight, read-only view of market breadth using the public Stooq CSV endpoint. The kernel-level component runs in a dedicated user-space service that periodically issues an HTTP GET request to `https://stooq.com/q/d/l/?s=spx&i=csv`. The response is parsed line-by-line to extract the total number of advancing and declining symbols, the advance-decline ratio, and the net change. These metrics are stored in a fixed-size shared memory region allocated from the kernel heap, allowing any privileged process to query the latest values via a simple ioctl interface.

The service is launched by the init script after networking is configured. It registers a timer with the scheduler to refresh the data every five minutes, respecting the host-gate policy that network operations must succeed before the next cycle. If a request times out, the service falls back to the secondary Stooq mirror `https://stooq.com/q/d/l/?s=spx&i=csv&d=1` without extending the timeout window, ensuring the system remains responsive.

All parsing logic is written in portable C11, avoiding dynamic allocation and external libraries. Errors are logged through the kernel console and do not propagate to user space, preserving system stability. The design follows CIOS best practices: no secrets are embedded, the module is additive to the existing code base, and all changes are covered by unit tests that verify correct handling of malformed CSV rows and network failures.
