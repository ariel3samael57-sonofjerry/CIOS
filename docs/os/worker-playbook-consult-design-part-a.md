# Worker Playbook Consult Design Part A

<!-- drafted by the CIOS dev queue (job #541, model tier mid); merged on green CI, reported -->
## Design: Queue Worker Consults Self-Improve Playbook on Junk-Patch Retry (Part A: Smaller Slice)

The queue worker's retry path should consult the self-improve playbook to handle junk-patches effectively. This involves checking if the current patch attempt is part of a larger retry cycle and adjusting the prompt accordingly.

### Implementation Steps

1. **Check Retry Count**: When a patch fails, increment the retry count for that specific patch.
2. **Consult Self-Improve Playbook**: If the retry count exceeds a predefined threshold, consult the self-improve playbook to determine the next action. For example, the playbook might suggest reducing the prompt size (`reduce_prompt`).
3. **Adjust Prompt**: Apply the suggested adjustment from the playbook to the patch request.
4. **Retry Patch**: Resubmit the adjusted patch to the queue.

### Testing Plan

To ensure the implementation works as expected, perform the following tests:

1. **Unit Tests**:
   - Write unit tests for the function that checks the retry count and consults the self-improve playbook.
   - Verify that the function correctly applies adjustments based on the playbook entries.

2. **Integration Tests**:
   - Simulate a series of patch retries where the retry count exceeds the threshold.
   - Ensure that the queue worker adjusts the prompt according to the playbook suggestions.
   - Confirm that the patched is resubmitted successfully after the adjustment.

3. **End-to-End Tests**:
   - Run end-to-end tests that simulate real-world scenarios where patches fail multiple times.
   - Monitor the queue worker's behavior and verify that it consistently follows the self-improve playbook recommendations.

By following these steps, we can ensure that the queue worker effectively consults the self-improve playbook during junk-patch retries, improving the overall reliability and efficiency of the system.
