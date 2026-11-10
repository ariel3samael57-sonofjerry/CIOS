/*
 * cios-cc: minimal C subset compiler for the CIOS kernel shell.
 *
 * Supported:
 *   - int variables (stack locals)
 *   - expressions: + - * / % ( ) unary-
 *   - comparisons: == != < > <= >=
 *   - assignment: name = expr;
 *   - if (expr) { ... } [else { ... }]
 *   - while (expr) { ... }
 *   - print(expr);
 *   - return expr;
 *
 * Compiles to x86-64 machine code in a buffer and runs it in-kernel.
 * Builtin print() calls a kernel helper via a fixed absolute call.
 */
#include "include/kernel.h"

#define MAX_SRC     4096
#define MAX_CODE    8192
#define MAX_VARS    32
#define MAX_NAME    32
#define MAX_TOKENS  1024

enum {
    TK_EOF = 0, TK_INT, TK_IF, TK_ELSE, TK_WHILE, TK_RETURN, TK_PRINT,
    TK_IDENT, TK_NUM,
    TK_LPAREN, TK_RPAREN, TK_LBRACE, TK_RBRACE, TK_SEMI, TK_ASSIGN,
    TK_PLUS, TK_MINUS, TK_STAR, TK_SLASH, TK_PERCENT,
    TK_EQ, TK_NE, TK_LT, TK_GT, TK_LE, TK_GE
};

struct token {
    int type;
    int64_t num;
    char name[MAX_NAME];
};

static const char *src;
static int pos;
static struct token tokens[MAX_TOKENS];
static int ntok, tok_i;

static uint8_t code[MAX_CODE];
static int code_len;

static char vars[MAX_VARS][MAX_NAME];
static int nvars;

static int err;
static char err_msg[64];

/* ---- helpers ---- */
static int is_alpha(char c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c == '_';
}
static int is_digit(char c) { return c >= '0' && c <= '9'; }
static int is_alnum(char c) { return is_alpha(c) || is_digit(c); }

static int streq(const char *a, const char *b) {
    while (*a && *b && *a == *b) { a++; b++; }
    return *a == *b;
}

static void set_err(const char *m) {
    if (err) return;
    err = 1;
    int i = 0;
    while (m[i] && i < 63) { err_msg[i] = m[i]; i++; }
    err_msg[i] = 0;
}

/* ---- lexer ---- */
static void lex(void) {
    ntok = 0;
    pos = 0;
    while (src[pos] && ntok < MAX_TOKENS - 1) {
        char c = src[pos];
        if (c == ' ' || c == '\t' || c == '\n' || c == '\r') { pos++; continue; }
        if (c == '/' && src[pos+1] == '/') {
            while (src[pos] && src[pos] != '\n') pos++;
            continue;
        }
        struct token *t = &tokens[ntok];
        t->name[0] = 0;
        t->num = 0;

        if (is_alpha(c)) {
            int n = 0;
            while (is_alnum(src[pos]) && n < MAX_NAME - 1)
                t->name[n++] = src[pos++];
            t->name[n] = 0;
            if (streq(t->name, "int")) t->type = TK_INT;
            else if (streq(t->name, "if")) t->type = TK_IF;
            else if (streq(t->name, "else")) t->type = TK_ELSE;
            else if (streq(t->name, "while")) t->type = TK_WHILE;
            else if (streq(t->name, "return")) t->type = TK_RETURN;
            else if (streq(t->name, "print")) t->type = TK_PRINT;
            else t->type = TK_IDENT;
            ntok++;
            continue;
        }
        if (is_digit(c)) {
            int64_t v = 0;
            while (is_digit(src[pos]))
                v = v * 10 + (src[pos++] - '0');
            t->type = TK_NUM;
            t->num = v;
            ntok++;
            continue;
        }
        if (c == '=' && src[pos+1] == '=') { t->type = TK_EQ; pos += 2; ntok++; continue; }
        if (c == '!' && src[pos+1] == '=') { t->type = TK_NE; pos += 2; ntok++; continue; }
        if (c == '<' && src[pos+1] == '=') { t->type = TK_LE; pos += 2; ntok++; continue; }
        if (c == '>' && src[pos+1] == '=') { t->type = TK_GE; pos += 2; ntok++; continue; }
        switch (c) {
        case '(': t->type = TK_LPAREN; break;
        case ')': t->type = TK_RPAREN; break;
        case '{': t->type = TK_LBRACE; break;
        case '}': t->type = TK_RBRACE; break;
        case ';': t->type = TK_SEMI; break;
        case '=': t->type = TK_ASSIGN; break;
        case '+': t->type = TK_PLUS; break;
        case '-': t->type = TK_MINUS; break;
        case '*': t->type = TK_STAR; break;
        case '/': t->type = TK_SLASH; break;
        case '%': t->type = TK_PERCENT; break;
        case '<': t->type = TK_LT; break;
        case '>': t->type = TK_GT; break;
        default: set_err("bad char"); return;
        }
        pos++;
        ntok++;
    }
    tokens[ntok].type = TK_EOF;
}

static struct token *cur(void) { return &tokens[tok_i]; }
static struct token *eat(int type) {
    if (cur()->type != type) { set_err("unexpected token"); return cur(); }
    return &tokens[tok_i++];
}
static int match(int type) {
    if (cur()->type == type) { tok_i++; return 1; }
    return 0;
}

/* ---- variables ---- */
static int find_var(const char *name) {
    for (int i = 0; i < nvars; i++)
        if (streq(vars[i], name)) return i;
    return -1;
}
static int add_var(const char *name) {
    int id = find_var(name);
    if (id >= 0) return id;
    if (nvars >= MAX_VARS) { set_err("too many vars"); return 0; }
    int n = 0;
    while (name[n] && n < MAX_NAME - 1) { vars[nvars][n] = name[n]; n++; }
    vars[nvars][n] = 0;
    return nvars++;
}
/* slot i is at [rbp - 8*(i+1)] */

/* ---- codegen ---- */
static void emit(uint8_t b) {
    if (code_len < MAX_CODE) code[code_len++] = b;
    else set_err("code too large");
}
static void emit32(uint32_t v) {
    emit(v & 0xff); emit((v >> 8) & 0xff);
    emit((v >> 16) & 0xff); emit((v >> 24) & 0xff);
}
static void emit64(uint64_t v) {
    for (int i = 0; i < 8; i++) emit((v >> (i * 8)) & 0xff);
}

/* push rax */
static void emit_push_rax(void) { emit(0x50); }
/* pop rcx */
/* pop rdx */
static void emit_pop_rdx(void) { emit(0x5A); }
static void emit_pop_rax(void) { emit(0x58); }
/* mov rax, imm64 */
static void emit_mov_rax_imm(int64_t v) {
    emit(0x48); emit(0xB8); emit64((uint64_t)v);
}
/* mov rax, [rbp - imm8]  (imm8 as positive offset from rbp) */
static void emit_load_var(int id) {
    int off = -8 * (id + 1);
    emit(0x48); emit(0x8B); emit(0x45); emit((uint8_t)off);
}
/* mov [rbp - imm8], rax */
static void emit_store_var(int id) {
    int off = -8 * (id + 1);
    emit(0x48); emit(0x89); emit(0x45); emit((uint8_t)off);
}

/* forward patch for jmps */
static int emit_jmp32(void) {
    emit(0xE9);
    int at = code_len;
    emit32(0);
    return at;
}
static int emit_jz32(void) {
    /* test rax,rax; jz rel32 */
    emit(0x48); emit(0x85); emit(0xC0);
    emit(0x0F); emit(0x84);
    int at = code_len;
    emit32(0);
    return at;
}
static void patch32(int at, int target) {
    int32_t rel = (int32_t)(target - (at + 4));
    code[at] = rel & 0xff;
    code[at+1] = (rel >> 8) & 0xff;
    code[at+2] = (rel >> 16) & 0xff;
    code[at+3] = (rel >> 24) & 0xff;
}

/* kernel helper for print – address patched at run */
static void cc_print_helper(int64_t v) {
    console_write_dec((uint64_t)v);
    console_write("\n");
}

/* ---- parser / codegen ---- */
static void parse_expr(void);

static void parse_primary(void) {
    if (match(TK_NUM)) {
        emit_mov_rax_imm(tokens[tok_i - 1].num);
        return;
    }
    if (cur()->type == TK_IDENT) {
        int id = find_var(cur()->name);
        if (id < 0) { set_err("unknown var"); return; }
        tok_i++;
        emit_load_var(id);
        return;
    }
    if (match(TK_LPAREN)) {
        parse_expr();
        eat(TK_RPAREN);
        return;
    }
    if (match(TK_MINUS)) {
        parse_primary();
        /* neg rax */
        emit(0x48); emit(0xF7); emit(0xD8);
        return;
    }
    set_err("expected expression");
}

static void parse_mul(void) {
    parse_primary();
    while (cur()->type == TK_STAR || cur()->type == TK_SLASH ||
           cur()->type == TK_PERCENT) {
        int op = cur()->type;
        tok_i++;
        emit_push_rax();
        parse_primary();
        emit(0x48); emit(0x89); emit(0xC1); /* mov rcx, rax */
        emit_pop_rdx();                      /* lhs in rdx */
        if (op == TK_STAR) {
            emit(0x48); emit(0x0F); emit(0xAF); emit(0xD1); /* imul rdx,rcx */
            emit(0x48); emit(0x89); emit(0xD0);             /* mov rax,rdx */
        } else {
            emit(0x48); emit(0x89); emit(0xD0); /* mov rax, rdx */
            emit(0x48); emit(0x99);             /* cqo */
            if (op == TK_SLASH) {
                emit(0x48); emit(0xF7); emit(0xF9); /* idiv rcx */
            } else {
                emit(0x48); emit(0xF7); emit(0xF9); /* idiv rcx */
                emit(0x48); emit(0x89); emit(0xD0); /* mov rax, rdx (remainder) */
            }
        }
    }
}

static void parse_add(void) {
    parse_mul();
    while (cur()->type == TK_PLUS || cur()->type == TK_MINUS) {
        int op = cur()->type;
        tok_i++;
        emit_push_rax();
        parse_mul();
        emit(0x48); emit(0x89); emit(0xC1); /* mov rcx, rax */
        emit_pop_rax();
        if (op == TK_PLUS) {
            emit(0x48); emit(0x01); emit(0xC8); /* add rax, rcx */
        } else {
            emit(0x48); emit(0x29); emit(0xC8); /* sub rax, rcx */
        }
    }
}

static void parse_rel(void) {
    parse_add();
    while (cur()->type == TK_LT || cur()->type == TK_GT ||
           cur()->type == TK_LE || cur()->type == TK_GE ||
           cur()->type == TK_EQ || cur()->type == TK_NE) {
        int op = cur()->type;
        tok_i++;
        emit_push_rax();
        parse_add();
        emit(0x48); emit(0x89); emit(0xC1); /* mov rcx, rax */
        emit_pop_rax();
        emit(0x48); emit(0x39); emit(0xC8); /* cmp rax, rcx */
        /* setCC al; movzx rax, al */
        uint8_t cc;
        if (op == TK_LT) cc = 0x9C;      /* setl */
        else if (op == TK_GT) cc = 0x9F; /* setg */
        else if (op == TK_LE) cc = 0x9E; /* setle */
        else if (op == TK_GE) cc = 0x9D; /* setge */
        else if (op == TK_EQ) cc = 0x94; /* sete */
        else cc = 0x95;                  /* setne */
        emit(0x0F); emit(cc); emit(0xC0);
        emit(0x48); emit(0x0F); emit(0xB6); emit(0xC0);
    }
}

static void parse_expr(void) { parse_rel(); }

static void parse_block(void);
static void parse_stmt(void);

static void parse_stmt(void) {
    if (err) return;

    if (cur()->type == TK_IDENT && tokens[tok_i + 1].type == TK_ASSIGN) {
        int id = find_var(cur()->name);
        if (id < 0) { set_err("unknown var"); return; }
        tok_i++;
        eat(TK_ASSIGN);
        parse_expr();
        emit_store_var(id);
        eat(TK_SEMI);
        return;
    }

    if (match(TK_PRINT)) {
        eat(TK_LPAREN);
        parse_expr();
        eat(TK_RPAREN);
        eat(TK_SEMI);
        /* mov rdi, rax; mov rax, imm64 helper; call rax */
        emit(0x48); emit(0x89); emit(0xC7);
        emit(0x48); emit(0xB8);
        emit64((uint64_t)cc_print_helper);
        emit(0xFF); emit(0xD0); /* call rax */
        return;
    }

    if (match(TK_RETURN)) {
        parse_expr();
        eat(TK_SEMI);
        /* leave; ret */
        emit(0xC9); /* leave */
        emit(0xC3); /* ret */
        return;
    }

    if (match(TK_IF)) {
        eat(TK_LPAREN);
        parse_expr();
        eat(TK_RPAREN);
        int jz = emit_jz32();
        if (match(TK_LBRACE)) parse_block();
        else parse_stmt();
        if (match(TK_ELSE)) {
            int jmp = emit_jmp32();
            patch32(jz, code_len);
            if (match(TK_LBRACE)) parse_block();
            else parse_stmt();
            patch32(jmp, code_len);
        } else {
            patch32(jz, code_len);
        }
        return;
    }

    if (match(TK_WHILE)) {
        int start = code_len;
        eat(TK_LPAREN);
        parse_expr();
        eat(TK_RPAREN);
        int jz = emit_jz32();
        if (match(TK_LBRACE)) parse_block();
        else parse_stmt();
        int back = emit_jmp32();
        patch32(back, start);
        patch32(jz, code_len);
        return;
    }

    if (match(TK_LBRACE)) {
        parse_block();
        return;
    }

    /* bare expression statement */
    parse_expr();
    eat(TK_SEMI);
}

static void parse_block(void) {
    while (cur()->type != TK_RBRACE && cur()->type != TK_EOF && !err)
        parse_stmt();
    eat(TK_RBRACE);
}

/* Fix int declarations: int name; or int name = expr; */
static void parse_program(void) {
    /* prologue: push rbp; mov rbp,rsp; sub rsp, MAX_VARS*8 */
    emit(0x55);
    emit(0x48); emit(0x89); emit(0xE5);
    emit(0x48); emit(0x81); emit(0xEC); emit32(MAX_VARS * 8);

    while (cur()->type != TK_EOF && !err) {
        if (match(TK_INT)) {
            if (cur()->type != TK_IDENT) { set_err("expected name"); return; }
            char name[MAX_NAME];
            int i = 0;
            while (cur()->name[i] && i < MAX_NAME - 1) {
                name[i] = cur()->name[i]; i++;
            }
            name[i] = 0;
            int id = add_var(name);
            tok_i++;
            if (match(TK_ASSIGN)) {
                parse_expr();
                emit_store_var(id);
            }
            eat(TK_SEMI);
            continue;
        }
        parse_stmt();
    }

    /* default return 0 */
    emit_mov_rax_imm(0);
    emit(0xC9);
    emit(0xC3);
}

/* ---- public API ---- */
int cc_compile(const char *source) {
    src = source;
    err = 0;
    err_msg[0] = 0;
    code_len = 0;
    nvars = 0;
    tok_i = 0;
    lex();
    if (err) return -1;
    parse_program();
    if (err) return -1;
    return code_len;
}

int64_t cc_run(void) {
    typedef int64_t (*fn_t)(void);
    /* code buffer must be executable – identity map is RWX for low mem */
    fn_t f = (fn_t)code;
    return f();
}

const char *cc_error(void) { return err_msg; }

void cc_report(void) {
    console_write("cios-cc: ");
    console_write_dec(code_len);
    console_write(" bytes code, ");
    console_write_dec(nvars);
    console_write(" vars\n");
}
