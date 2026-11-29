#include <stdio.h>
#include <stdlib.h>

// Function to list all installed packages
void list_packages() {
    printf("Listing all installed packages...\n");
}

// Function to install a package
void install_package(const char *package_name) {
    printf("Installing package: %s\n", package_name);
}

// Function to uninstall a package
void uninstall_package(const char *package_name) {
    printf("Uninstalling package: %s\n", package_name);
}

// Main function to handle commands
int main(int argc, char *argv[]) {
    if (argc < 2) {
        fprintf(stderr, "Usage: seal-package-manager <command> [options]\n");
        return 1;
    }

    const char *command = argv[1];
    if (strcmp(command, "list") == 0) {
        list_packages();
    } else if (strcmp(command, "install") == 0 && argc > 2) {
        install_package(argv[2]);
    } else if (strcmp(command, "uninstall") == 0 && argc > 2) {
        uninstall_package(argv[2]);
    } else {
        fprintf(stderr, "Unknown command: %s\n", command);
        return 1;
    }

    return 0;
}
