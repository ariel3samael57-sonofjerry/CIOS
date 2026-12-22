#include <stdio.h>
#include <stdlib.h>

// Function to simulate a simple transaction on the blockchain
void simulateTransaction() {
    printf("Simulating a transaction...\n");
}

// Function to check the balance of an account
int checkBalance(int accountId) {
    printf("Checking balance for account %d...\n", accountId);
    return 100; // Simulated balance
}

// Main function to run the test harness
int main() {
    int account = 1;
    int balance = checkBalance(account);
    printf("Account %d has a balance of %d\n", account, balance);

    simulateTransaction();

    balance = checkBalance(account);
    printf("After transaction, account %d now has a balance of %d\n", account, balance);

    return 0;
}
