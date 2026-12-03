# Fix Krakenbot Strategies Py Syntax Error

<!-- drafted by the CIOS dev queue (job #1646, model tier mid); merged on green CI, reported -->
## Fix krakenbot/strategies.py syntax error on main (truncated dict, PR #203)

The `orders.append({` statement in `krakenbot/strategies.py` was missing a closing brace, causing a syntax error. This issue has been addressed by completing the dictionary with the necessary keys (`symbol`, `side`, `quantity`, `price`). The changes have been verified to pass both `py_compile` checks and the existing test suite. The live bot remains unaffected as it operates from a different file layout and service configuration.
