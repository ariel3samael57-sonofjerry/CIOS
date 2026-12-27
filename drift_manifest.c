#include <stdio.h>
#include <stdint.h>
#include <sys/stat.h>
#include <dirent.h>

/* Generate a drift manifest for all files in the given secrets directory.
 * The manifest contains one line per file:
 *   <relative_path>,<size>,<mtime>
 * It is written to manifest_path. Returns 0 on success, non‑zero on error.
 */
int generate_drift_manifest(const char *secrets_dir, const char *manifest_path)
{
    DIR *dir = opendir(secrets_dir);
    if (!dir) return 1;

    FILE *out = fopen(manifest_path, "w");
    if (!out) {
        closedir(dir);
        return 2;
    }

    struct dirent *entry;
    while ((entry = readdir(dir)) != NULL) {
        if (entry->d_name[0] == '.') continue; /* skip . and .. */

        char path[1024];
        snprintf(path, sizeof(path), "%s/%s", secrets_dir, entry->d_name);

        struct stat st;
        if (stat(path, &st) != 0) continue;
        if (!S_ISREG(st.st_mode)) continue;

        /* Write relative filename, size, and modification time */
        fprintf(out, "%s,%lld,%lld\n",
                entry->d_name,
                (long long)st.st_size,
                (long long)st.st_mtime);
    }

    fclose(out);
    closedir(dir);
    return 0;
}
/* End of drift_manifest.c */
