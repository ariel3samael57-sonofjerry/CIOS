# Draft Numerics Rigor Spec For Fixed Poin

<!-- drafted by the CIOS dev queue (job #12122, model tier large); merged on green CI, reported -->
## Draft numerics rigor spec for fixed-point arithmetic in Skynet

This section defines acceptance criteria for fixed-point numerics used inside Skynet components. All arithmetic must remain in paper or testnet environments. No mainnet execution, live wallets, or external keys are permitted at any stage.

Fixed-point values use a consistent Q format across modules. Addition, subtraction, multiplication, and division must produce results whose error stays below one unit in the last place relative to a reference double implementation. Saturation and rounding modes are declared once per module and verified by unit tests that compare against the same reference.

Test vectors cover edge cases including zero, maximum magnitude, sign changes, and overflow paths. Each vector records the exact input pair, the expected fixed-point result, and the measured deviation. A change passes only when every vector matches and the host gate reports green status.

Diversity and stability checks run on the same vectors after each modification. If turnover exceeds the documented milli-unit threshold the patch is rejected. All evidence consists of test output plus the minimal unified diff that introduces the verified logic.
