#include <stdio.h>
#include <stdlib.h>

// Define ERC-20 token structure
typedef struct {
    char *symbol;
    unsigned long total_supply;
} ERC20Token;

// Function to mint tokens
void mint_tokens(ERC20Token *token, unsigned long amount) {
    token->total_supply += amount;
    printf("Minted %lu tokens. Total supply now: %lu\n", amount, token->total_supply);
}

// Function to burn tokens
void burn_tokens(ERC20Token *token, unsigned long amount) {
    if (amount > token->total_supply) {
        printf("Error: Not enough tokens to burn.\n");
        return;
    }
    token->total_supply -= amount;
    printf("Burned %lu tokens. Total supply now: %lu\n", amount, token->total_supply);
}

int main() {
    ERC20Token my_token = {"TEST", 1000};
    mint_tokens(&my_token, 500);
    burn_tokens(&my_token, 200);
    return 0;
}
