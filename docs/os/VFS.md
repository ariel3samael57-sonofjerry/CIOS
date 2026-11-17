# Vfs

<!-- drafted by the CIOS dev queue (job #59, model tier mid); needs human review -->
## VFS Path Rules

In CIOS version 0.99.0, path resolution inside kernel/vfs.c relies on vfs_resolve to transform arbitrary input paths into canonical, absolute paths before node lookup proceeds. When an input path does not begin with a leading slash, vfs_resolve prefixes the string with the current working directory of the calling context. Absolute paths bypass this prefix step and resolve directly from the virtual file system root.

During traversal, vfs_resolve parses the path component by component and applies standard normalisation rules. Sequences of repeated slashes are collapsed into a single directory separator. A component consisting of a single dot is discarded, leaving the current traversal position unchanged. A component consisting of two dots pops the most recent segment from the accumulated path, preventing traversal above the root directory by clamping references at the root node. Trailing slashes on non-empty canonical paths are trimmed unless referring explicitly to the root directory itself.

Unit tests for kernel/vfs.c validate this normalisation behaviour across edge cases. Test cases exercise empty components, multiple contiguous slashes such as triple slashes, redundant current-directory dots, and chains of parent-directory lookups that attempt to escape the root boundary. Additional test routines verify that relative inputs combined with nested working directories correctly resolve to the expected absolute targets without memory corruption or buffer overruns.
