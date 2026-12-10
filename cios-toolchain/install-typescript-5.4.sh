#!/bin/sh
set -e
echo "Toolchain job: install TypeScript 5.4"
cios-toolchain install typescript@5.4 --fallback gemini, groq, openrouter, local
