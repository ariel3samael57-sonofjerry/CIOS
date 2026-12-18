## stdlib numerics package manifest example

name: numerics
version: 0.1.0
description: freestanding C11 numeric primitives
exports: [add, mul, div]
deps: []
target: [x86_64, aarch64, riscv64]
license: paper-only
test: test_vectors
ci: green only
