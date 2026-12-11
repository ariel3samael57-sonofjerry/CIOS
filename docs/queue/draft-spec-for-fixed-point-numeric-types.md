# Draft Spec For Fixed Point Numeric Types

<!-- drafted by the CIOS dev queue (job #1824, model tier mid); merged on green CI, reported -->
## Draft Spec for Fixed-Point Numeric Types in AI Lang for EDA Tooling

Fixed-point numeric types are essential for simulations and digital design tools due to their precision and efficiency. In AI languages used for electronic design automation (EDA), supporting fixed-point arithmetic is crucial for accurate modeling of hardware components.

### Key Features

1. **Precision**: Fixed-point numbers allow precise representation of fractional values without the overhead of floating-point arithmetic. This is particularly useful in simulations where accuracy is paramount but performance is also critical.

2. **Efficiency**: Operations on fixed-point numbers can often be performed more efficiently than those on floating-point numbers, making them ideal for resource-constrained environments like embedded systems.

3. **Range**: Fixed-point numbers have a finite range, which can be configured based on the application's requirements. This allows for efficient use of memory and computational resources.

### Implementation Considerations

- **Language Support**: Ensure that the AI language supports fixed-point types natively. If not, consider using libraries or extensions that provide this functionality.

- **Conversion**: Provide mechanisms for converting between fixed-point and floating-point representations. This ensures compatibility with existing tools and data formats.

- **Arithmetic Operations**: Implement basic arithmetic operations (addition, subtraction, multiplication, division) for fixed-point numbers. These should be optimized for performance.

- **Comparison Operators**: Define comparison operators to facilitate sorting and searching of fixed-point numbers.

- **Edge Cases**: Address edge cases such as overflow, underflow, and rounding errors to ensure robustness.

### Example Usage


// Define a fixed-point type with 8 bits for the integer part and 8 bits for the fractional part
typedef struct {
    int integerPart;
    unsigned int fractionalPart;
} FixedPoint;

// Function to add two fixed-point numbers
FixedPoint add(FixedPoint a, FixedPoint b) {
    FixedPoint result;
    // Perform addition logic here
    return result;
}

// Main function to demonstrate usage
int main() {
    FixedPoint num1 = {1, 128}; // 1.5
    FixedPoint num2 = {2, 64};  // 2.25
    FixedPoint sum = add(num1, num2);
    // Output the result
    return 0;
}


This draft specification outlines the key features and considerations for implementing fixed-point numeric types in AI languages used for EDA tooling. By ensuring precision, efficiency, and robust handling of edge cases, we can support advanced simulations and designs effectively.

<!-- drafted by the CIOS dev queue (job #7527, model tier large); merged on green CI, reported -->
## Draft spec for fixed-point numeric types in AI lang for simulation

This document outlines a paper-only language capability for fixed-point numeric types inside AI lang when used for kernel simulation workloads. The design targets freestanding C11 contexts such as those in evolve.c and fitness modules where integer arithmetic replaces floating-point operations to maintain deterministic results across test vectors. 

Fixed-point values use a 32-bit representation with an explicit scale factor chosen at compile time. Addition, subtraction, multiplication, and division routines operate on the scaled integers and return results that stay within the same format. Saturation and rounding modes are defined to match observed behavior in existing Monte Carlo and regime walk code. 

The specification requires that any implementation contain executable logic rather than comments or placeholders. Tests must exercise the routines directly and must fail when the logic is absent. All changes remain confined to testnet or paper environments with no connection to live systems. 

Host gate verification and CI results serve as the final acceptance criteria. Evidence consists of passing test output together with the exact diff that introduced the routines. The approach favors a measured remote validation path to avoid repeated local failures.
