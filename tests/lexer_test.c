#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Function to parse hexadecimal literals
int parse_hex(const char *hex_str) {
    return strtol(hex_str, NULL, 16);
}

// Function to parse binary literals
int parse_binary(const char *binary_str) {
    int result = 0;
    while (*binary_str != '\0') {
        result <<= 1;
        if (*binary_str == '1') {
            result |= 1;
        }
        binary_str++;
    }
    return result;
}

// Function to parse integer literals
int parse_integer(const char *integer_str) {
    return atoi(integer_str);
}

// Unit test for parse_hex
void test_parse_hex() {
    printf("Testing parse_hex...\n");
    if (parse_hex("1A") != 26 || parse_hex("FF") != 255) {
        printf("Test failed!\n");
        exit(1);
    }
    printf("Test passed!\n");
}

// Unit test for parse_binary
void test_parse_binary() {
    printf("Testing parse_binary...\n");
    if (parse_binary("1010") != 10 || parse_binary("1111") != 15) {
        printf("Test failed!\n");
        exit(1);
    }
    printf("Test passed!\n");
}

// Unit test for parse_integer
void test_parse_integer() {
    printf("Testing parse_integer...\n");
    if (parse_integer("123") != 123 || parse_integer("-456") != -456) {
        printf("Test failed!\n");
        exit(1);
    }
    printf("Test passed!\n");
}

int main() {
    test_parse_hex();
    test_parse_binary();
    test_parse_integer();
    return 0;
}
