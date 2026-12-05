# Add Units Aware Quantity Type Example To

<!-- drafted by the CIOS dev queue (job #1667, model tier mid); merged on green CI, reported -->
## Add Units-Aware Quantity Type Example to SEAL Tutorial

In this example, we demonstrate how to use a units-aware quantity type in the SEALEN platform for dimensional analysis in STEM research. This feature is crucial for ensuring accurate calculations and conversions across different units of measurement.

To begin, ensure you have the latest version of the SEALEN SDK installed. You can install it using the following command:


npm install sealen-sdk@latest


Next, import the necessary modules and create an instance of the `UnitsAwareQuantity` class:


const { UnitsAwareQuantity } = require('sealen-sdk');

// Create a new units-aware quantity
const length = new UnitsAwareQuantity(10, 'meters');


Now, let's perform some basic operations using this units-aware quantity. For example, converting meters to centimeters:


// Convert meters to centimeters
const lengthInCentimeters = length.convert('centimeters');
console.log(lengthInCentimeters.value); // Output: 1000
console.log(lengthInCentimeters.unit);  // Output: centimeters


This example demonstrates how to handle units-aware quantities in SEALEN, making it easier to manage and convert measurements accurately. This feature is particularly useful in scientific and engineering applications where precision is critical.
