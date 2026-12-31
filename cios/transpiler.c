#include <stdio.h>
#include <string.h>

typedef struct {
    const char *src;
    const char *dst;
} Rule;

static const Rule rules[] = {
    {"int", "i32"},
    {"void", "void"},
    {"return", "ret"},
    {"if", "if"},
    {"else", "else"},
    {"while", "while"},
    {"for", "for"},
    {"struct", "struct"},
    {"enum", "enum"},
    {"typedef", "type"},
    {"const", "const"},
    {"static", "static"},
    {"extern", "extern"},
    {"#include", "import"},
    {"#define", "define"},
    {"#ifdef", "ifdef"},
    {"#endif", "endif"},
    {"#ifndef", "ifndef"},
    {"#else", "else"},
    {"#elif", "elif"},
    {"#pragma", "pragma"},
    {"#error", "error"},
    {"#warning", "warning"},
    {"#line", "line"},
    {"#undef", "undef"},
    {"#if", "if"},
    {"#else", "else"},
    {"#endif", "endif"},
    {"#elif", "elif"},
    {"#pragma", "pragma"},
    {"#error", "error"},
    {"#warning", "warning"},
    {"#line", "line"},
    {"#undef", "undef"},
    {"#if", "if"},
    {"#else", "else"},
    {"#endif", "endif"},
    {"#elif", "elif"},
};
