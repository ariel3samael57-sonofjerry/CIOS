#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MODEL_PATH "/path/to/Qwen2.5-Coder-7B"
#define SERVER_PORT "8080"

void start_llama_server() {
    char command[256];
    snprintf(command, sizeof(command), "llama-server --model %s --port %s", MODEL_PATH, SERVER_PORT);
    system(command);
}

void stop_llama_server() {
    system("pkill -f llama-server");
}

int main() {
    // Start the llama server
    start_llama_server();

    // Perform inference using the llama server
    printf("Performing inference using llama server...\n");

    // Stop the llama server
    stop_llama_server();

    return 0;
}
