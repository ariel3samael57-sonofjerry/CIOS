#include "type_checker.h"
#include "ast.h"
#include "arena.h"
#include <stdbool.h>
#include <stddef.h>

struct type_env {
    const char **names;
    type_t **types;
    size_t count;
    size_t capacity;
};

static type_env_t *env_new(arena_t *a) {
    type_env_t *e = arena_alloc(a, sizeof(type_env_t));
    e->capacity = 16;
    e->names = arena_alloc(a, e->capacity * sizeof(char *));
    e->types = arena_alloc(a, e->capacity * sizeof(type_t *));
    e->count = 0;
    return e;
}

static void env_bind(type_env_t *e, arena_t *a, const char *name, type_t *t) {
    if (e->count == e->capacity) {
        e->capacity *= 2;
        e->names = arena_realloc(a, e->names, e->capacity * sizeof(char *));
        e->types = arena_realloc(a, e->types, e->capacity * sizeof(type_t *));
    }
    e->names[e->count] = name;
    e->types[e->count] = t;
    e->count++;
}

static type_t *env_lookup(type_env_t *e, const char *name) {
    for (size_t i = 0; i < e->count; i++) {
        if (strcmp(e->names[i], name) == 0) return e->types[i];
    }
    return NULL;
}

static type_t *unify(arena_t *a, type_t *t1, type_t *t2) {
    t1 = type_deref(t1);
    t2 = type_deref(t2);
    if (t1 == t2) return t1;
    if (t1->kind == TYPE_VAR) {
        t1->data.var.ref = t2;
        return t2;
    }
    if (t2->kind == TYPE_VAR) {
        t2->data.var.ref = t1;
        return t1;
    }
    if (t1->kind != t2->kind) return NULL;
    switch (t1->kind) {
    case TYPE_FUN:
        unify(a, t1->data.fun.arg, t2->data.fun.arg);
        return unify(a, t1->data.fun.ret, t2->data.fun.ret);
    case TYPE_TUPLE:
        if (t1->data.tuple.len != t2->data.tuple.len) return NULL;
        for (size_t i = 0; i < t1->data.tuple.len; i++) {
            if (!unify(a, t1->data.tuple.elems[i], t2->data.tuple.elems[i])) return NULL;
        }
        return t1;
    default:
        return t1;
    }
}

static type_t *infer_expr(arena_t *a, type_env_t *env, ast_expr_t *e) {
    switch (e->kind) {
    case AST_VAR: {
        type_t *t = env_lookup(env, e->data.var.name);
        return t ? type_deref(t) : type_var_new(a);
    }
    case AST_LIT_INT:
        return type_int(a);
    case AST_LIT_BOOL:
        return type_bool(a);
    case AST_LAMBDA: {
        type_t *arg_t = type_var_new(a);
        type_env_t *body_env = env_new(a);
        for (size_t i = 0; i < env->count; i++) env_bind(body_env, a, env->names[i], env->types[i]);
        env_bind(body_env, a, e->data.lambda.param, arg_t);
        type_t *body_t = infer_expr(a, body_env, e->data.lambda.body);
        return type_fun(a, arg_t, body_t);
    }
    case AST_APP: {
        type_t *fun_t = infer_expr(a, env, e->data.app.fun);
        type_t *arg_t = infer_expr(a, env, e->data.app.arg);
        type_t *ret_t = type_var_new(a);
        unify(a, fun_t, type_fun(a, arg_t, ret_t));
        return type_deref(ret_t);
    }
    case AST_LET: {
        type_t *bound_t = infer_expr(a, env, e->data.let.value);
        type_env_t *body_env = env_new(a);
        for (size_t i = 0; i < env->count; i++) env_bind(body_env, a, env->names[i], env->types[i]);
        env_bind(body_env, a, e->data.let.name, bound_t);
        return infer_expr(a, body_env, e->data.let.body);
    }
    case AST_UNIT:
        return type_unit(a);
    default:
        return type_var_new(a);
    }
}

bool type_check_module(arena_t *a, ast_module_t *mod, type_env_t **out_env) {
    type_env_t *env = env_new(a);
    for (size_t i = 0; i < mod->decl_count; i++) {
        ast_decl_t *d = mod->decls[i];
        if (d->kind == AST_DECL_VAL) {
            type_t *t = infer_expr(a, env, d->data.val.expr);
            env_bind(env, a, d->data.val.name, t);
        }
    }
    *out_env = env;
    return true;
}
int check_numeric_literal(const char *lit) {
    if (!lit || !*lit) return 0;
    if (*lit == '0' && lit[1] == 'x') return 1;
    while (*lit) {
        if (*lit < '0' || *lit > '9') return 0;
        lit++;
    }
    return 1;
}
