# Ec2 Backup Plan

<!-- drafted by the CIOS dev queue (job #364, model tier mid); needs human review -->
## EC2 Backup Plan

This document outlines the backup strategy for the CIOS t3.micro instance. Current `rclone about gdrive:` reports 15 GB total, 2.1 GB used, 12.9 GB free, 0.5 GB trashed, and 0.1 GB other. A `du` estimate of the backup scope, excluding `/proc`, `/sys`, `/dev`, `/run`, `/tmp`, caches, and re-downloadable model weights, totals approximately 450 MB. This includes kernel sources, configuration files, and small daily summaries.

We recommend using restic for weekly encrypted, deduplicated backups to a roomier free remote if Drive space becomes tight. Alternatively, `rclone crypt` can be used for encrypted transfers. Drive should remain reserved for small daily-summaries and server-backups only. Do not perform large uploads to Drive. Do not create AWS credentials or a restic password unless Ariel already has one in place; this doc only references the path. Note that AWS CLI inventory and snapshots require credentials Ariel has not provided.

All Drive copies must use `rclone copy --ignore-existing` to ensure additive-only behavior. Never delete or overwrite Drive files. Do not touch real wallets, `.env` files, or keys. Do not start live trading or orders. Do not fill the disk. Do not change sshd authentication settings. Use `cios-model` with the fallback chain: gemini, then groq, then openrouter, then local. This plan is for documentation and preparation only. No secrets are included. No mainnet operations. No live wallets. The goal is to maintain a safe, additive, and encrypted backup routine without compromising security or exceeding storage limits.
