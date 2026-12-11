# Document Skynet Hdl Gate Primitives With

<!-- drafted by the CIOS dev queue (job #6400, model tier large); merged on green CI, reported -->
## Document Skynet HDL gate primitives with test vectors

Skynet HDL gate primitives provide hardware interfacing checks for the CIOS kernel on paper or testnet setups. The primitives cover dimensional validation, fee awareness, and failure classification without live deployment. det3_gate accepts pointer, revision, and hash inputs to enforce entry conditions. fee_aware_entry evaluates expected edge against roundtrip costs for risk gating. ENGRES performs dimensional checks on supplied values. zf1 defines failure classes for job, service, timer, gate, and PR categories. 

Test vectors exercise these gates under controlled conditions to confirm logic paths. Vectors target boundary cases for each primitive and record pass or fail outcomes. The approach requires real implementation in the target files so that tests fail before the change and pass after. Documentation records the vectors, expected results, and verification steps. All activity remains within the stated constraints for CI green status and additive drive updates.
