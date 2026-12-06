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
/*
 * Simple shell implementation for the CIOS kernel.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

void parse_command(char *command) {
    // Placeholder for command parsing logic
}

int main() {
    char buffer[256];
    while (1) {
        printf("sh> ");
        fgets(buffer, sizeof(buffer), stdin);
        buffer[strcspn(buffer, "\n")] = '\0';

        if (strcmp(buffer, "exit") == 0) {
            break;
        }

        parse_command(buffer);
    }
    return 0;
}

void parse_command(char *command) {
    char *token = strtok(command, " ");
    if (token != NULL && strcmp(token, "if") == 0) {
        token = strtok(NULL, " ");
        if (token != NULL) {
            int condition = atoi(token);
            token = strtok(NULL, " ");
            if (condition) {
                if (token != NULL && strcmp(token, "then") == 0) {
                    token = strtok(NULL, " ");
                    if (token != NULL) {
                        printf("%s\n", token);
                    }
                }
            } else {
                if (token != NULL && strcmp(token, "else") == 0) {
                    token = strtok(NULL, " ");
                    if (token != NULL) {
                        printf("%s\n", token);
                    }
                }
            }
        }
    } else if (token != NULL && strcmp(token, "while") == 0) {
        token = strtok(NULL, " ");
        if (token != NULL) {
            int condition = atoi(token);
            token = strtok(NULL, " ");
            if (condition) {
                if (token != NULL && strcmp(token, "do") == 0) {
                    token = strtok(NULL, " ");
                    if (token != NULL) {
                        printf("%s\n", token);
                    }
                }
            }
        }
    } else {
        printf("Unknown command: %s\n", command);
    }
}
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <fcntl.h>

int main() {
    char *path;
    char *filename;
    int fd;
    struct stat s;

    if (stat("/path/to/hello.txt", &s) == 0) {
        printf("File exists\n");
    } else {
        printf("File does not exist\n");
    }

    printf("Hello, world!\n");

    if (fork() == 0) {
        fcntl(fd, F_SETFD, FD_CLOEXEC);
        printf("Created file\n");
        stat("/path/to/foo", &s);
        printf("File exists\n");

        if (s.st_mode & S_IFREG) {
            /* Use the stdout file descriptor for redirects */
            fprintf(stdout, "%s\n", "Hello, world!");
        }
    } else {
        /* Use the stderr file descriptor for redirects */
        fprintf(stderr, "%s\n", "Hello, world!");
    }

    fclose(fd);

    return 0;
}
