#include <stdio.h>
#include <string.h>

int tokenize(char *input, char **tokens, int max_tokens) {
    int token_count = 0;
    char *token = strtok(input, " \t\n");
    while (token != NULL && token_count < max_tokens) {
        tokens[token_count++] = token;
        token = strtok(NULL, " \t\n");
    }
    return token_count;
}

int main() {
    char input[] = "echo 'Hello, World!' | cat";
    char *tokens[10];
    int count = tokenize(input, tokens, 10);

    for (int i = 0; i < count; i++) {
        printf("Token %d: %s\n", i, tokens[i]);
    }

    return 0;
}
