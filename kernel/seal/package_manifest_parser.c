/*
 * Copyright (c) 2023 Your Company Name. All rights reserved.
 *
 * This software is provided "as is", without warranty of any kind,
 * express or implied, including but not limited to the warranties
 * of merchantability, fitness for a particular purpose and
 * noninfringement. In no event shall the authors or copyright holders
 * be liable for any claim, damages or other liability, whether in an
 * action of contract, tort or otherwise, arising from, out of or in
 * connection with the software or the use or other dealings in the
 * software.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    char name[256];
    char version[32];
} PackageManifest;

int parse_package_manifest(const char *manifest_path, PackageManifest *manifest) {
    FILE *file = fopen(manifest_path, "r");
    if (!file) {
        perror("Failed to open package manifest file");
        return -1;
    }

    if (fscanf(file, "%255s %31s", manifest->name, manifest->version) != 2) {
        fprintf(stderr, "Invalid package manifest format\n");
        fclose(file);
        return -1;
    }

    fclose(file);
    return 0;
}

