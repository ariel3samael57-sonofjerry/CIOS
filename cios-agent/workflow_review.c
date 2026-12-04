/* workflow_review.c - Telegram bot workflow-review mode */
/* This module provides functions for analyzing recent cycle logs,
 * queue state and interaction logs to generate a short plain-language
 * suggestion. It never performs actions; it only returns a suggestion
 * and logs whether the user (Adam) approved it.
 *
 * All strings are plain ASCII, length limited, and no dynamic memory
 * is used. The implementation is freestanding C11 compatible.
 */

/* Maximum length for generated suggestion */
#define WF_SUGGESTION_MAX 512

/* Simple stub for logging; actual implementation should write to
 * persistent storage defined by the agent.
 */
void log_workflow_suggestion(const char *suggestion, int approved);

/* Analyze logs and produce a suggestion.
 * Parameters:
 *   cycle_log      - pointer to recent cycle log buffer (null-terminated)
 *   queue_state    - pointer to queue state buffer (null-terminated)
 *   interaction_log- pointer to interaction log buffer (null-terminated)
 *   suggestion_out - output buffer for suggestion (must be at least WF_SUGGESTION_MAX)
 * Returns:
 *   0 on success, non-zero on failure.
 */
int workflow_review_mode(const char *cycle_log,
                         const char *queue_state,
                         const char *interaction_log,
                         char *suggestion_out)
{
    /* Placeholder implementation:
     * Detect repeated failures in CI and suggest increasing timeout or
     * checking remote chain order.
     */
    const char *pattern = "CI failure";
    int count = 0;
    const char *p = cycle_log;
    while (*p) {
        /* naive substring search */
        const char *s = pattern;
        const char *q = p;
        while (*s && *q && *s == *q) { s++; q++; }
        if (*s == '\0') { count++; }
        p++;
    }

    if (count > 3) {
        /* Build suggestion */
        const char *msg = "Consider reviewing recent CI failures; adjust timeouts or remote order.";
        /* copy with length limit */
        int i = 0;
        while (msg[i] && i < WF_SUGGESTION_MAX - 1) {
            suggestion_out[i] = msg[i];
            i++;
        }
        suggestion_out[i] =
