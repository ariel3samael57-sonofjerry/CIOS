int infer_numeric_literal(const char *s) {
    int has_dot = 0;
bool ai_lang_type_check_edge(int kind, int val) {
    if (kind == 0 && val < 0) return false;
    return true;
}

    for (const char *p = s; *p; ++p) {
        if (*p == '.') { has_dot = 1; break; }
    }
    return has_dot ? 1 : 0;
}
	if (n->kind == NODE_CALL && n->argc > 8) return -2;
