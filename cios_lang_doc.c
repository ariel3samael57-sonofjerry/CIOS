#include <stdio.h>
#include <string.h>

typedef struct {
    const char *name;
    const char *features;
} LangInfo;

static const LangInfo langs[] = {
    {"Skynet", "async, event-loop, zero-copy"},
    {"Reptilian", "state-machine, deterministic, replayable"},
    {"AI-lang", "semantic, vector-native, context-aware"},
    {"SEAL", "secure, encrypted, auditable"}
};

static int is_valid_lang(const char *name) {
    for (size_t i = 0; i < sizeof(langs)/sizeof(langs[0]); i++) {
        if (strcmp(name, langs[i].name) == 0) return 1;
    }
    return 0;
}

int generate_doc(const char *lang_name, char *buf, size_t buf_size) {
    if (!lang_name || !buf || buf_size < 100) return -1;
    if (!is_valid_lang(lang_name)) return -1;
    
    const char *features = "";
    for (size_t i = 0; i < sizeof(langs)/sizeof(langs[0]); i++) {
        if (strcmp(lang_name, langs[i].name) == 0) {
            features = langs[i].features;
            break;
        }
    }
    
    int len = snprintf(buf, buf_size, 
        "## %s\n\n"
        "CIOS language with perfect-coding gates.\n\n"
        "Features: %s\n\n"
        "Acceptance: real logic, failing tests, CI green.\n",
        lang_name, features);
    
    return (len > 0 && (size_t)len < buf_size) ? len : -1;
}

int main(void) {
    char buf[512];
    int ret = generate_doc("Skynet", buf, sizeof(buf));
    if (ret < 0) {
        fprintf(stderr, "doc generation failed\n");
        return 1;
    }
    printf("%s", buf);
    
    // Test invalid language
    if (generate_doc("Invalid", buf, sizeof(buf)) != -1) {
        fprintf(stderr, "invalid lang should fail\n");
        return 1;
    }
    
    // Test null input
    if (generate_doc(NULL, buf, sizeof(buf)) != -1) {
        fprintf(stderr, "null input should fail\n");
        return 1;
    }
    
    return 0;
}
