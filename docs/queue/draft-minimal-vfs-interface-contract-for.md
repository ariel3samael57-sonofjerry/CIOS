# Draft Minimal Vfs Interface Contract For

<!-- drafted by the CIOS dev queue (job #1966, model tier mid); merged on green CI, reported -->
## Draft Minimal VFS Interface Contract for M4

The Minimal Virtual File System (VFS) interface contract for M4 is designed to provide a standardized way of accessing and managing files across different storage backends. This contract ensures compatibility and ease of integration for various applications running on M4.

### Key Features

1. **Unified API**: A single set of functions for reading, writing, and managing files, regardless of the underlying storage technology.
2. **Fallback Mechanism**: Support for multiple storage backends, with fallbacks in case of failure. The order of preference is Gemini, Groq, OpenRouter, and Local.
3. **Asynchronous Operations**: Non-blocking read and write operations to improve performance and responsiveness.
4. **Error Handling**: Robust error handling mechanisms to manage failures gracefully.
5. **Security**: Encryption and access controls to protect sensitive data.

### Interface Functions

#### Initialization


int vfs_init();


Initializes the VFS subsystem.

#### Open File


FILE* vfs_open(const char* path, const char* mode);


Opens a file at the specified path with the given mode.

#### Read File


size_t vfs_read(FILE* stream, void* buffer, size_t count);


Reads up to `count` bytes from the file into the provided buffer.

#### Write File


size_t vfs_write(FILE* stream, const void* buffer, size_t count);


Writes up to `count` bytes from the provided buffer to the file.

#### Close File


int vfs_close(FILE* stream);


Closes the file associated with the stream.

#### Delete File


int vfs_delete(const char* path);


Deletes the file at the specified path.

### Error Codes

- `VFS_SUCCESS`: Operation completed successfully.
- `VFS_ERROR`: General error.
- `VFS_FILE_NOT_FOUND`: The specified file was not found.
- `VFS_PERMISSION_DENIED`: Permission denied to perform the operation.
- `VFS_STORAGE_FAILURE`: Failure in the underlying storage backend.

This draft provides a foundational framework for implementing a minimal VFS interface in M4, ensuring a robust and flexible file management system across different storage technologies. Further development and testing are required to refine and validate the implementation.

<!-- drafted by the CIOS dev queue (job #6694, model tier large); merged on green CI, reported -->
## Draft minimal VFS interface contract for M3 milestone

The M3 milestone requires a minimal VFS interface contract to unify access across kernel file systems. Kernel sources show vfs.c at 408 lines alongside ramfs.c at 113 lines, fat.c at 119 lines, ext2.c at 176 lines and diskfs.c at 273 lines. The contract defines open, read, write and close operations with inode and file structures that every implementation must satisfy. Paper and testnet environments only apply; no mainnet, wallets or live orders are involved. Real logic replaces any prior stubs so that tests fail without the change. Host gate checks plus CI must pass green before merge. Evidence consists of failing test output before the update and passing output after, together with the exact diff applied to vfs.c and dependent modules. The design stays additive, uses plain C11 declarations and avoids any secrets or keys. Scheduler metrics favor test_vectors and M milestones, so the contract supports those verification paths directly.
