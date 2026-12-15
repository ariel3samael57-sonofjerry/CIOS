#!/bin/sh
set -e
echo "server sweep start"
recon_runner --mode sweep --fallback gemini, groq, openrouter, local
echo "server sweep done"
