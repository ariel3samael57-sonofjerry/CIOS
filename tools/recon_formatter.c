// Recon language code formatter (paper-only implementation)
// SPDX-License-Identifier: MIT
//
// This formatter provides a simple whitespace normalization for .recon files.
// It operates in a freestanding environment without libc; only basic types
// and minimal helper functions are used. The implementation is intentionally
// minimal and suitable for testnet or paper usage only.

// Define a minimal size type if not provided.
typedef unsigned long size_t;

// Simple helper to check for whitespace characters.
static int is_ws(char c) {
    return c == ' ' || c == '\t' || c == '\n' || c == '\r';
}

// format_recon:
//   input  - pointer to input buffer (not null-terminated)
//   in_len - length of input buffer
//   output - pointer to output buffer (must have outsize bytes)
//   outsize- size of output buffer
// Returns number of bytes written to output, or 0 on error (e.g., insufficient space).
//
// The formatter collapses consecutive whitespace into a single space and
// removes leading/trailing whitespace on each line.
size_t format_recon(const char *input, size_t in_len, char *output, size_t outsize) {
    size_t out_idx = 0;
    size_t i = 0;
    int line_ws = 1; // track leading whitespace
    while (i < in_len) {
        char c = input[i];
        if (c == '\n' || c == '\r') {
            // End of line: write newline if space permits
            if (out_idx + 1 >= outsize) return 0;
            output[out_idx++] = '\n';
            line_ws = 1;
            ++i;
            continue;
        }
        if (is_ws(c)) {
            // Skip multiple whitespace, but ensure a single space between tokens
            // Only insert a space if previous char was not whitespace and not at line start
            // Look ahead to find next non-whitespace
            size_t j = i + 1;
            while (j < in_len && is_ws(input[j])) ++j;
            if (!line_ws && j < in_len && input[j] != '\n' && input[j] != '\r') {
                if (out_idx + 1 >= outsize) return 0;
                output[out_idx++] = ' ';
            }
            i = j;
            continue;
        }
        // Non-whitespace character
        if (out_idx + 1 >= outsize) return 0;
        output[out_idx++] = c;
        line_ws = 0;
        ++i;
    }
    // Null-terminate if space permits
    if (out_idx < outsize) {
        output[out_idx] = '\0';
