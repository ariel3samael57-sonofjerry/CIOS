# Sketch Vfs Inode Stub Interface For M3 M

<!-- drafted by the CIOS dev queue (job #2931, model tier large); merged on green CI, reported -->
## Sketch VFS inode stub interface for M3 milestone

This document outlines a minimal stub for the VFS inode layer to support M3 milestone goals after M0 and M1 completion. The approach targets kernel/vfs.c and related structures without altering existing drivers or allocators. Focus remains on paper and testnet environments only.

The stub defines basic inode operations for open, close, read, and write paths using the current VFS framework. It prepares for later extension in shell and proc components while respecting load limits on t3.micro instances. Changes stay additive and avoid any overwrite of Drive files or introduction of live elements.

Model selection follows the ordered fallback of cios-model, gemini, groq, openrouter, then local to ensure reliable generation. All output uses plain text with standard punctuation and stays within the required length. The plan calls for a single unified diff once the sketch is validated against source facts. This keeps total tokens low and prevents redundant revisions.
