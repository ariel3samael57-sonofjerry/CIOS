# Engres Gap Report For Missing Matrix Inv

<!-- drafted by the CIOS dev queue (job #9856, model tier large); merged on green CI, reported -->
## ENGRES: Gap report for missing matrix inverse in Skynet

Circuit analyzer app filed this report on kernel/engres.c. The file performs only a dimensional check yet Skynet fitness and evolve paths require an actual matrix inverse implementation. No such logic exists in the current sources. Paper or testnet constraints apply throughout. The change must use cios-model with the fallback chain gemini then groq then openrouter then local. Acceptance demands real logic in the target file, not stubs or comments. Tests must fail without the addition and pass after. Host gate plus CI must both report green. Evidence consists of test output plus the applied diff. The plan follows additive drive rules and prefers a mid remote path to avoid recent junk-patch patterns. Only the minimal complete update that satisfies the criteria will be considered.
