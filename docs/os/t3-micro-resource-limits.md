# T3 Micro Resource Limits

<!-- drafted by the CIOS dev queue (job #453, model tier mid); merged on green CI, reported -->
## CIOS: t3.micro Resource Limits

To ensure efficient operation of your CIOS environment, please adhere to the following guidelines:

- **Memory Usage**: Keep your CI jobs under 913 MB RAM. This includes all processes and services running within the job.

- **Disk Usage**: Limit disk usage to no more than 70%. Monitor and clean up unnecessary files to maintain performance.

- **Network Configuration**: Use the `cios-model` with fallbacks in the order: Gemini, Groq, OpenRouter, and finally local resources. This ensures availability and reduces latency.

- **Paper Trading Only**: All development and testing should be done using paper trading environments. Avoid any interactions with real wallets or keys until after the specified date.

By following these guidelines, you can help prevent resource contention and ensure smooth operation of your CIOS environment.
