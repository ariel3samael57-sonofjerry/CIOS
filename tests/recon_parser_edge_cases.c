/* Recon language parser edge case tests */
/* These tests validate handling of unusual but valid syntax constructs. */

/* Test: Empty input should produce no AST nodes */
static void test_empty_input(void) {
    const char *src = "";
    struct ast_node *root = parse_recon(src);
    assert(root == NULL);
}

/* Test: Single identifier without delimiters */
static void test_single_identifier(void) {
    const char *src = "foo";
    struct ast_node *root = parse_recon(src);
    assert(root != NULL);
    assert(root->type == AST_IDENTIFIER);
    assert(strcmp(root->ident, "foo") == 0);
    ast_free(root);
}

/* Test: Nested brackets with whitespace */
static void test_nested_brackets_whitespace(void) {
    const char *src = " [  [ bar ]  ] ";
    struct ast_node *root = parse_recon(src);
    assert(root != NULL);
    assert(root->type == AST_LIST);
    assert(root->children[0]->type == AST_LIST);
    assert(strcmp(root->children[0]->children[0]->ident, "bar") == 0);
    ast_free(root);
}

/* Test: Escaped characters inside string */
static void test_escaped_string(void) {
    const char *src = "\"Line\\nTab\\tQuote\\\"\"";
    struct ast_node *root = parse_recon(src);
    assert(root != NULL);
    assert(root->type == AST_STRING);
    assert(strcmp(root->string, "Line\nTab\tQuote\"") == 0);
    ast_free(root);
}

/* Register tests */
void register_recon_edge_tests(void) {
    test_register("recon/empty_input", test_empty_input);
    test_register("recon/single_identifier", test_single_identifier);
    test_register("recon/nested_brackets_whitespace", test_nested_brackets_whitespace);
    test_register("recon/escaped_string", test_escaped_string);
}

/* End of file */
