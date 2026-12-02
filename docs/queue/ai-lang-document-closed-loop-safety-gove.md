# Ai Lang Document Closed Loop Safety Gove

<!-- drafted by the CIOS dev queue (job #783, model tier large); merged on green CI, reported -->
## AI Lang: Document closed-loop safety governor limits

The closed-loop safety governor enforces strict bounds on all AI Lang operations within CIOS. Maximum execution time per cycle is capped at 30 seconds on the primary model. Resource limits include no more than 70 percent disk utilization and a 2 GB ceiling on tool storage under the cios tools budget. Memory and CPU usage must respect the t3.micro load guard at all times. The model chain begins with cios-model and falls back to gemini, then groq, then openrouter, and finally local only when prior options time out. All activity remains restricted to paper or testnet environments. No mainnet access, real wallets, keys, secrets, or live trading commands are permitted. The governor aborts any run that exceeds these thresholds or attempts disallowed actions. Changes are applied only after host gate and test passage. This setup prevents overload while maintaining additive progress in kernel development.
