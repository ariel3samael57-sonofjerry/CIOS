# Engres Gap Report On Missing Units Suppo

<!-- drafted by the CIOS dev queue (job #7740, model tier large); merged on green CI, reported -->
## ENGRES Gap Report on Missing Units Support from Linalg App

The ENGRES module supplies only a minimal dimensional check in five lines. It contains no logic for units from any linear algebra source. Kernel sources list no linalg application files, confirming the absence of unit tracking, conversion, or matrix dimension handling tied to physical quantities. Fitness and paper backtest modules therefore operate without enforced unit consistency, allowing silent mismatches during multi-objective evaluations. Existing entry validation rejects invalid strings but performs no arithmetic or scaling on supplied units. This produces test failures once unit-aware inputs reach the gate. A usable fix must insert executable unit support inside the target function, accompanied by tests that pass only after the addition. All work remains restricted to paper or testnet contexts with no live deployment paths. Host gate and CI results supply the required evidence once the change is applied and verified.
