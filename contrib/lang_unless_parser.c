#include "lang_unless.h"

void parse_unless_statement(Parser *parser) {
    if (!match_token(parser, "unless")) {
        return;
    }

    match_token(parser, "<");
    Expression *condition = parse_expression(parser);
    match_token(parser, ">");

    if (match_token(parser, "{")) {
        Block *block = parse_block(parser);
        Node *node = create_node(NODE_UNLESS, condition, block);
        add_node_to_current_scope(parser->current_scope, node);
    } else if (match_token(parser, "else")) {
        Block *true_block = parse_block(parser);
        match_token(parser, "}");
        Block *false_block = parse_block(parser);
        Node *node = create_node(NODE_UNLESS_ELSE, condition, true_block, false_block);
        add_node_to_current_scope(parser->current_scope, node);
    } else {
        error("Expected '{' or 'else' after unless condition.");
    }
}

void register_unless_keyword(Parser *parser) {
    register_keyword(parser, "unless", parse_unless_statement);
}
