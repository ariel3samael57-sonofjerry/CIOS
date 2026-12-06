/*
 * Copyright (c) 2023 Your Company Name. All rights reserved.
 *
 * This software may be modified and distributed under the terms
 * of the MIT license. See the LICENSE file for details.
 */

#include "seal.h"
#include <lsp/lsp_client.h>

void seal_report_error(const char *error_message) {
    lsp_diagnostic_t diagnostic;
    memset(&diagnostic, 0, sizeof(diagnostic));
    diagnostic.range.start.line = 0;
    diagnostic.range.start.character = 0;
    diagnostic.range.end.line = 0;
    diagnostic.range.end.character = 0;
    diagnostic.severity = LSP_DIAGNOSTIC_SEVERITY_ERROR;
    strcpy(diagnostic.message, error_message);

    lsp_client_send_diagnostics(&diagnostic);
}

void seal_handle_compiler_errors(void) {
    // Placeholder for compiler error handling logic
    const char *compiler_error = "Compiler error occurred";
    seal_report_error(compiler_error);
}
