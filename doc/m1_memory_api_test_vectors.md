## M1 Memory Management API Test Vectors

Skynet C backend M1 covers alloc, free, align, boundary. Vector 1: alloc(1024) returns non-null, 8-byte aligned. Vector 2: free after alloc succeeds, no leak. Vector 3: alloc(0) returns null. Vector 4: alloc(SIZE_MAX) returns null. Vector 5: repeated alloc/free 100 times stable. All vectors use plain C11, no libc, host testable on paper.
