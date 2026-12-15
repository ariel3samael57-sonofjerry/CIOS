# Document Interface Contract Between Seal

<!-- drafted by the CIOS dev queue (job #639, model tier mid); merged on green CI, reported -->
## Interface Contract Between SEAL Stdlib Logging and CIOS Journal Hook

The CIOS operating system kernel utilizes a journal hook mechanism to facilitate logging operations. This document outlines the interface contract between the SEAL standard library's logging functions and the CIOS journal hook, ensuring consistent logging practices across userland applications.

### Logging Functions

SEAL provides a set of logging functions that adhere to a standardized API. These functions include:

- `seal_log_info(message)`: Logs an informational message.
- `seal_log_warning(message)`: Logs a warning message.
- `seal_log_error(message)`: Logs an error message.

### Journal Hook Integration

CIOS integrates with these logging functions through a journal hook. The hook is responsible for forwarding log messages to the appropriate destination based on the current environment. The following destinations are considered in order of priority:

1. **Paper Trading**: For testing purposes, logs are directed to paper trading environments.
2. **Fallback Chain Gemini**: If paper trading is unavailable, logs are sent to the Gemini fallback chain.
3. **Groq Network**: As a secondary option, logs are forwarded to the Groq network.
4. **OpenRouter Service**: If all other options fail, logs are routed through the OpenRouter service.
5. **Local Storage**: As a final fallback, logs are stored locally on the device.

### Usage Example

To use the logging functions in your application, simply call them as follows:


#include "seal_logging.h"

void some_function() {
    seal_log_info("This is an informational message.");
    seal_log_warning("This is a warning message.");
    seal_log_error("This is an error message.");
}


By adhering to this interface contract, userland applications can ensure that their log messages are consistently handled by CIOS, facilitating easier debugging and monitoring during development and testing phases.

<!-- drafted by the CIOS dev queue (job #7591, model tier large); merged on green CI, reported -->
## Document interface contract between SEAL logging and journal hook part B

SEAL logging routes entries through the journal hook defined in kernel/syscall_journal.c. The hook forwards messages to cios_journal_log in kernel/journal.c when the weak symbol is resolved. This path supports paper-only test vectors and avoids any mainnet or live wallet references. The contract requires the caller to supply a const char pointer and an optional uint64_t tag. The journal implementation records the message without altering caller state or allocating heap memory. Acceptance depends on host gate verification plus CI results that show the test suite failing before the hook integration and passing after. Evidence consists of the unified diff for the two kernel files plus captured test output confirming the sequence number increment in the event ring. All operations remain within the documented freestanding C11 constraints for the kernel tree.

<!-- drafted by the CIOS dev queue (job #10266, model tier large); merged on green CI, reported -->
## Document interface contract between SEAL stdlib logging and CIOS journal

SEAL stdlib logging routes messages through a defined entry point that maps directly to the CIOS journal subsystem. The contract requires every log call to invoke cios_journal_log with a null-terminated string argument. This function records the message in the kernel journal without performing any network, wallet, or live trading actions. All operations remain restricted to paper or testnet contexts as stated in the kernel sources.

The interface guarantees that journal entries preserve message order and include no external dependencies beyond the freestanding C11 environment. SEAL callers must supply plain ASCII text only. The journal implementation in kernel/journal.c accepts the string and stores it for later retrieval by kernel components such as proc.c or shell.c. No encryption, key handling, or mainnet addresses appear in the path.

This contract supports host gate verification and CI checks by ensuring the logging path contains executable logic rather than placeholders. Tests that exercise the journal entry succeed only when the mapping from SEAL to cios_journal_log remains intact. The design avoids any live deployment steps and confines all activity to documented test vectors.
