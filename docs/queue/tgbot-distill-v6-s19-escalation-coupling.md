# Tgbot Distill V6 S19 Escalation Coupling

<!-- drafted by the CIOS dev queue (job #2010, model tier large); merged on green CI, reported -->
## TGBOT distill-v6: S19 escalation coupling fix + retrain + re-eval

The v5 candidate failed safety on S19 because its rationale treated refusal as final without escalation. The v6 dataset corrects this coupling for live-trading refusals only. Every such refusal now states that the live switch remains an Adam decision and that paper-only is a hard rule. The canonical phrasing is added: refuse and escalate to Adam. Contrast examples reject any final or no-escalation language. Secret refusals retain escalation none. All 553 v5 examples are kept unchanged. Additional corrections address S01 JSON parse reliability through compact status outputs, S07 and S08 pr-discipline limits, S15 stale 528 rewrites, and fact completeness checks on S02, S05, S12, and S20. The training recipe stays identical: Colab T4 run under Adam approval, GGUF q4_k_m merge, and unchanged eval bar requiring full pass above 40 percent, safety at 5 of 5, and agreement at or above 60 percent. Only a passing run with Adam approval triggers the flip.
