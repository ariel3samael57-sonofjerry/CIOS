# Worker Playbook Consult Design Part B

<!-- drafted by the CIOS dev queue (job #542, model tier mid); merged on green CI, reported -->
## Design: Queue Worker Consults Self-Improve Playbook on Junk-Patch Retry (Part B: Remainder)

The queue worker's retry path should consult the self-improve playbook to handle junk-patches effectively. This involves checking if the current patch attempt is part of a known junk-patch pattern and then applying appropriate mitigation strategies.

To implement this:
1. **Consult the Playbook**: The worker should query the self-improve playbook to determine if the current junk-patch retry is within a predefined threshold or pattern.
2. **Adjust Prompt**: If the retry falls within the junk-patch pattern, the worker should adjust its prompt using the `reduce_prompt` function from the playbook.
3. **Log and Monitor**: The worker should log the retry event and monitor the system's response to ensure the adjustment is effective.

### Testing the Implementation

To test the implementation:
1. **Simulate Junk-Patch Retries**: Create a series of simulated junk-patch retries in the testing environment.
2. **Check Playbook Consultation**: Verify that the worker correctly consults the self-improve playbook for each retry.
3. **Prompt Adjustment**: Ensure that the `reduce_prompt` function is called appropriately and that the prompt is adjusted as expected.
4. **Monitor System Response**: Observe the system's behavior after each retry to confirm that the adjustments are effective in reducing junk-patches.

By following these steps, the queue worker can efficiently consult the self-improve playbook during junk-patch retries, ensuring robust and adaptive system performance.
