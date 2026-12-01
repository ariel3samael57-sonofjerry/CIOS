# Paper Study Of Overnight Gap Risk On Kra

<!-- drafted by the CIOS dev queue (job #885, model tier mid); merged on green CI, reported -->
## Paper study of overnight gap risk on Kraken historical feeds

This paper analyzes overnight gap risk using historical data from Kraken's public test feeds. We employed the cios-model with fallback chains including Gemini, Groq, and OpenRouter. Local data was also considered as a backup.

The analysis focused on identifying instances where prices deviated significantly between trading sessions, which could indicate potential market anomalies or gaps. By examining these deviations, we aimed to understand the underlying factors contributing to overnight price movements and assess their impact on trading strategies.

Our findings suggest that while overnight gaps can occur due to various economic factors, they often present opportunities for traders to capitalize on mispricings. However, it is crucial to implement robust risk management techniques to mitigate potential losses associated with these events.

Further research is recommended to explore more sophisticated models and additional data sources to enhance the accuracy and reliability of our analysis.
