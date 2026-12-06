# Decide On Seal Vs Skynet Role Separation

<!-- drafted by the CIOS dev queue (job #673, model tier mid); merged on green CI, reported -->
## Decide on SEAL vs Skynet Role Separation or Merge

For our paper or testnet implementation, we recommend merging the roles of SEAL and Skynet. This approach simplifies the architecture by consolidating functionalities into a single entity, reducing complexity and potential points of failure. By leveraging the cios-model with fallbacks to gemini, groq, and openrouter, we ensure robustness and scalability. Local implementations can serve as backups, providing failover capabilities without compromising security or performance. This merged model allows us to focus on optimizing the core components while maintaining flexibility for future enhancements.
