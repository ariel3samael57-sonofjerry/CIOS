#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Define a structure to hold license information
typedef struct {
    char source[256];
    char terms[256];
    char allowed_use[256];
    char attribution[256];
    char restrictions[256];
} LicenseInfo;

// Function to print license information
void printLicenseInfo(LicenseInfo *info) {
    printf("Source: %s\n", info->source);
    printf("Terms: %s\n", info->terms);
    printf("Allowed Use: %s\n", info->allowed_use);
    printf("Attribution: %s\n", info->attribution);
    printf("Restrictions: %s\n", info->restrictions);
}

// Function to add license information to the ledger
int addLicenseToLedger(LicenseInfo *info) {
    // Simulate adding to a ledger
    printf("Adding license for %s to ledger...\n", info->source);
    return 0;
}

// Main function to process training data licenses
int main(int argc, char *argv[]) {
    if (argc < 2) {
        fprintf(stderr, "Usage: %s <license_file>\n", argv[0]);
        return 1;
    }

    FILE *file = fopen(argv[1], "r");
    if (!file) {
        perror("Failed to open license file");
        return 1;
    }

    char buffer[1024];
    while (fgets(buffer, sizeof(buffer), file)) {
        LicenseInfo info;
        sscanf(buffer, "%[^,],%[^,],%[^,],%[^,],%[^\n]",
               info.source, info.terms, info.allowed_use,
               info.attribution, info.restrictions);

        printLicenseInfo(&info);
        if (addLicenseToLedger(&info) != 0) {
            fprintf(stderr, "Failed to add license to ledger\n");
            fclose(file);
            return 1;
        }
    }

    fclose(file);
    return 0;
}
