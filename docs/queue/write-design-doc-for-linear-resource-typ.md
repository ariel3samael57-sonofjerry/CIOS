# Write Design Doc For Linear Resource Typ

<!-- drafted by the CIOS dev queue (job #630, model tier mid); merged on green CI, reported -->
## Linear Resource Types in CIOS Contracts

Linear resource types in CIOS contracts ensure that resources can only be moved once, enhancing security and preventing double-spending. This feature is inspired by Move's linear types, providing a robust model for managing assets within smart contracts.

### Syntax

In CIOS, linear resources are declared using the `linear` keyword. For example:


linear struct Token {
    uint256 balance;
};


A linear resource cannot be duplicated or cloned. When a linear resource is passed to a function, it becomes exclusive to that function until it is returned or explicitly discarded.

### Type-Checker Rules

The CIOS type checker enforces strict rules for linear resources:
- A linear resource cannot be assigned to another variable.
- A linear resource must be explicitly returned or discarded at the end of its scope.
- Functions that take linear resources as parameters must return them or discard them.

### Safety Guarantees

Using linear resource types ensures several safety guarantees:
- **Prevent Double-Spending**: Resources can only be used once, reducing the risk of double-spending attacks.
- **Resource Integrity**: Ensures that resources are not accidentally lost or misused.
- **Concurrency Safety**: Simplifies concurrent programming by eliminating race conditions related to resource management.

### Example Usage

Here's an example of how linear resources can be used in a CIOS contract:


linear struct Coin {
    uint256 value;
};

linear Coin mintCoin(uint256 amount) {
    Coin coin = {amount};
    return coin;
}

void transferCoin(linear Coin coin, address recipient) {
    // Transfer logic here
    // Ensure the coin is discarded after use
}


In this example, the `mintCoin` function creates a new `Coin` and returns it. The `transferCoin` function takes ownership of the `Coin`, performs the transfer, and discards it. This ensures that each coin is only used once, maintaining the integrity of the asset.

By leveraging linear resource types, CIOS contracts can achieve higher levels of security and reliability, making them suitable for various applications, including decentralized finance and supply chain management.
