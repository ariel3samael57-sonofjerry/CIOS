#!/bin/sh
set -e
echo "testnet VM deploy"
cios-model --fallback gemini, groq, openrouter, local --deploy test.contract --vm local --net testnet
echo "deployed"
