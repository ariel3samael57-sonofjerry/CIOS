enum kind cq_infer_kind(const char *title) {
    if (strstr(title, "fix") || strstr(title, "rebase") || strstr(title, "impl"))
        return KIND_CODE;
    if (strstr(title, "design") || strstr(title, "doc"))
        return KIND_DOC;
    return KIND_DOC;
}

int cq_add(const char *title, enum kind k) {
    if (k == KIND_AUTO) k = cq_infer_kind(title);
    /* ... */
    return 0;
}
