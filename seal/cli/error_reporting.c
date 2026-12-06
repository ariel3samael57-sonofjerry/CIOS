#include <stdio.h>
#include <stdlib.h>

void report_error(const char *error_message) {
    fprintf(stderr, "Error: %s\n", error_message);
    exit(EXIT_FAILURE);
}

void handle_package_install_failure() {
    report_error("Failed to install package. Please check your network connection and try again.");
}

void handle_package_uninstall_failure() {
    report_error("Failed to uninstall package. Please ensure the package name is correct and try again.");
}

void handle_package_search_failure() {
    report_error("Failed to search packages. Please check your network connection and try again.");
}

void handle_package_update_failure() {
    report_error("Failed to update package. Please check your network connection and try again.");
}

void handle_generic_failure(const char *operation) {
    report_error(strcat(operation, " failed. Please check your input and try again."));
}
