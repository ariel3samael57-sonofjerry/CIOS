# Reptilian Document Local Chain Consensus

<!-- drafted by the CIOS dev queue (job #777, model tier mid); merged on green CI, reported -->
## Reptilian: Document Local Chain Consensus Test Vectors

To run and interpret the local consensus test results using Reptilian, follow these steps:

1. **Setup Environment**: Ensure your development environment is set up with the latest version of CIOs and its dependencies.

2. **Configure Test Parameters**:
   - Open the `cios-model` configuration file located at `config/cios-model.yaml`.
   - Set the `chain_type` to `local`.
   - Configure fallback chains as needed: `gemini`, `groq`, and `openrouter`.

3. **Run Tests**:
   - Execute the test suite by running the command: `make test-local-consensus`.
   - This command will initiate tests using the specified local chain setup.

4. **Interpret Results**:
   - After the tests complete, review the output logs in the `logs/local-consensus-test.log` file.
   - Look for sections labeled `Test Vector Summary` which provide detailed results for each test vector.
   - Check for any discrepancies between expected outcomes and actual results.

5. **Troubleshooting**:
   - If tests fail, check the logs for error messages and stack traces.
   - Ensure all configurations are correct and that there are no issues with the local chain setup.

By following these steps, you can effectively run and interpret the local consensus test results using Reptilian, ensuring the stability and reliability of your CIOs implementation.
