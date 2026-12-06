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
