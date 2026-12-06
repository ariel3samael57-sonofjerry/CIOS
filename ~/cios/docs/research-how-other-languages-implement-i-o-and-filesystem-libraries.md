# Research How Other Languages Implement I O And Filesystem Libraries

<!-- drafted by the CIOS dev queue (job #496, model tier mid); merged on green CI, reported -->
## Research: how other languages implement I/O and filesystem libraries

C exposes raw file descriptors and stdio buffering; paths are byte strings, directory walks use opendir/readdir. Rust wraps these in std::fs and std::path, with Path/PathBuf types, Read/Write traits, and buffered readers; errors are Result values. Go uses os.File, io.Reader/Writer interfaces, filepath for path manipulation, and filepath.WalkDir for directory traversal. Python layers io module classes (RawIOBase, BufferedIOBase, TextIOBase) over os-level calls, with pathlib.Path for paths and os.walk or pathlib.Path.rglob for walks. Java uses java.nio.file with Path, Files, and DirectoryStream, plus buffered streams and channels. Zig offers std.fs with explicit allocators and error unions, keeping paths as byte slices.

For CIOS, a native library should sit above kernel/vfs.c and kernel/fd.c, exposing a small set of types: a path type, a file handle, a buffered reader and writer, and a directory iterator. Scope: open, read, write, seek, close, stat, and directory listing. Test ideas: unit tests against a RAM-backed AIFS image via diskfs.c, plus host tests for path normalization and buffered I/O edge cases. Keep the surface minimal and freestanding C11 compatible.
