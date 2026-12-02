#!/bin/bash

# Set up environment variables for the CIOS cross toolchain
export CC=/path/to/cios-cross-toolchain/bin/x86_64-cios-gcc
export AR=/path/to/cios-cross-toolchain/bin/x86_64-cios-ar
export RANLIB=/path/to/cios-cross-toolchain/bin/x86_64-cios-ranlib

# Clone musl repository
git clone https://git.musl-libc.org/musl.git
cd musl

# Configure musl for cross-compilation
./configure --prefix=/path/to/install --host=x86_64-cios

# Build and install musl
make -j$(nproc)
make install

# Clean up
cd ..
rm -rf musl
