#include <stddef.h>
#include <stdint.h>
#include <string.h>

typedef struct {
    const char *key;
    const char *value;
} seal_hover_entry_t;

static const seal_hover_entry_t seal_keywords[] = {
    {"module", "SEAL module declaration"},
    {"func", "Function definition"},
    {"let", "Immutable binding"},
    {"mut", "Mutable binding"},
    {"if", "Conditional expression"},
    {"else", "Alternative branch"},
    {"match", "Pattern matching"},
    {"type", "Type alias"},
    {"struct", "Structure definition"},
    {"enum", "Enumeration definition"},
    {"impl", "Trait implementation"},
    {"trait", "Trait definition"},
    {"use", "Import declaration"},
    {"pub", "Public visibility"},
    {"const", "Compile-time constant"},
    {"async", "Asynchronous function"},
    {"await", "Await async value"},
    {"return", "Return from function"},
    {"break", "Exit loop"},
    {"continue", "Next iteration"},
    {NULL, NULL}
};

static const seal_hover_entry_t seal_types[] = {
    {"i8", "Signed 8-bit integer"},
    {"i16", "Signed 16-bit integer"},
    {"i32", "Signed 32-bit integer"},
    {"i64", "Signed 64-bit integer"},
    {"u8", "Unsigned 8-bit integer"},
    {"u16", "Unsigned 16-bit integer"},
    {"u32", "Unsigned 32-bit integer"},
    {"u64", "Unsigned 64-bit integer"},
    {"f32", "32-bit floating point"},
    {"f64", "64-bit floating point"},
    {"bool", "Boolean (true/false)"},
    {"char", "Unicode scalar value"},
    {"str", "UTF-8 string slice"},
    {"()", "Unit type"},
    {NULL, NULL}
};

const char *seal_hover_lookup(const char *word, size_t len) {
    for (size_t i = 0; seal_keywords[i].key; i++) {
        if (strlen(seal_keywords[i].key) == len &&
            strncmp(seal_keywords[i].key, word, len) == 0) {
            return seal_keywords[i].value;
        }
    }
    for (size_t i = 0; seal_types[i].key; i++) {
        if (strlen(seal_types[i].key) == len &&
            strncmp(seal_types[i].key, word, len) == 0) {
            return seal_types[i].value;
        }
    }
    return NULL;
}
void cios_lsp_hover_seal(const char *sym) {
    if (!sym) return;
    (void)sym;
}
