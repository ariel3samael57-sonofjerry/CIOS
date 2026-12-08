#include <stdio.h>
#include <string.h>
#include <stdlib.h>

typedef struct {
    char path[256];
    char kind[32];
    char model[32];
    char size[16];
    char acceptance[256];
    char evidence[256];
    char imports[256];
} JobSpec;

typedef struct {
    int valid;
    char error[256];
    char correction_log[256];
} DiagResult;

static int path_exists(const char *path) {
    FILE *f = fopen(path, "r");
    if (f) { fclose(f); return 1; }
    return 0;
}

static int is_valid_kind(const char *kind) {
    if (!kind || !*kind) return 0;
    if (strcmp(kind, "code") == 0) return 1;
    if (strcmp(kind, "doc") == 0) return 1;
    if (strcmp(kind, "test") == 0) return 1;
    if (strcmp(kind, "smart-contract") == 0) return 1;
    if (strcmp(kind, "build") == 0) return 1;
    if (strcmp(kind, "kbot-selfdev") == 0) return 1;
    if (strcmp(kind, "test_vectors") == 0) return 1;
    return 0;
}

static int is_valid_size(const char *size) {
    if (!size || !*size) return 0;
    if (strcmp(size, "S") == 0) return 1;
    if (strcmp(size, "M") == 0) return 1;
    if (strcmp(size, "L") == 0) return 1;
    return 0;
}

static int is_valid_model(const char *model) {
    if (!model || !*model) return 0;
    if (strcmp(model, "local") == 0) return 1;
    if (strcmp(model, "remote") == 0) return 1;
    return 1;
}

DiagResult validate_spec(JobSpec *spec) {
    DiagResult res = {0};
    res.valid = 1;
    res.error[0] = '\0';
    res.correction_log[0] = '\0';

    if (!spec) {
        res.valid = 0;
        strcpy(res.error, "NULL spec");
        return res;
    }

    if (!is_valid_kind(spec->kind)) {
        res.valid = 0;
        snprintf(res.error, sizeof(res.error), "Invalid kind: %s", spec->kind);
        return res;
    }

    if (!is_valid_size(spec->size)) {
        res.valid = 0;
        snprintf(res.error, sizeof(res.error), "Invalid size: %s", spec->size);
        return res;
    }

    if (!is_valid_model(spec->model)) {
        res.valid = 0;
        snprintf(res.error, sizeof(res.error), "Invalid model: %s", spec->model);
        return res;
    }

    if (!spec->path[0]) {
        res.valid = 0;
        strcpy(res.error, "Missing path");
        return res;
    }

    if (!path_exists(spec->path)) {
        if (strstr(spec->path, "TODO") || strstr(spec->path, "NEW")) {
            snprintf(res.correction_log, sizeof(res.correction_log), "Path %s marked as to-be-created", spec->path);
        } else {
            res.valid = 0;
            snprintf(res.error, sizeof(res.error), "Path does not exist: %s", spec->path);
            return res;
        }
    }

    if (!spec->acceptance[0]) {
        strcpy(spec->acceptance, "Acceptance: Tests pass");
        snprintf(res.correction_log, sizeof(res.correction_log), "Added missing acceptance criteria");
    }

    if (!spec->evidence[0]) {
        strcpy(spec->evidence, "Evidence: Test output");
        snprintf(res.correction_log, sizeof(res.correction_log), "Added missing evidence requirement");
    }

    if (spec->imports[0]) {
        char *saveptr = NULL;
        char *token = strtok_r(spec->imports, ",", &saveptr);
        while (token) {
            if (!path_exists(token)) {
                res.valid = 0;
                snprintf(res.error, sizeof(res.error), "Dangling import: %s", token);
                return res;
            }
            token = strtok_r(NULL, ",", &saveptr);
        }
    }

    return res;
}

int cq_add_validate(JobSpec *spec) {
    DiagResult res = validate_spec(spec);
    if (!res.valid) {
        fprintf(stderr, "REJECT: %s\n", res.error);
        return -1;
    }
    if (res.correction_log[0]) {
        fprintf(stderr, "CORRECTED: %s\n", res.correction_log);
    }
    return 0;
}

int planner_enqueue_validate(JobSpec *spec) {
    return cq_add_validate(spec);
}

int main(int argc, char **argv) {
    (void)argc;
    (void)argv;
    JobSpec spec = {0};
    strcpy(spec.path, "TODO/new_file.c");
    strcpy(spec.kind, "code");
    strcpy(spec.size, "S");
    strcpy(spec.model, "local");
    int rc = cq_add_validate(&spec);
    return rc;
}
