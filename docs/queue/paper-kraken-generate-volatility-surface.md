# Paper Kraken Generate Volatility Surface

<!-- drafted by the CIOS dev queue (job #683, model tier mid); merged on green CI, reported -->
## Paper Kraken: Generate Volatility Surface Heatmap

To generate a static PNG heatmap of implied versus realized volatility for paper analysis using the CIOS kernel, follow these steps:

1. **Install Dependencies**: Ensure you have the necessary libraries installed, including `cios-model`, `chain-gemini`, `groq`, and `openrouter`.

2. **Configure Environment**: Set up your environment variables if required by any of the dependencies.

3. **Run the Script**:
   - Execute the script using the command: `./generate_volatility_heatmap.sh`
   - This script will use `cios-model` as the primary model, falling back to `chain-gemini`, `groq`, and `openrouter` if needed.

4. **Output**: The script will output a static PNG heatmap named `volatility_surface.png` in the current directory.

This process is designed for paper trading environments, ensuring no real transactions occur. The heatmap provides insights into the volatility surface, aiding in strategic decision-making without impacting live markets.
