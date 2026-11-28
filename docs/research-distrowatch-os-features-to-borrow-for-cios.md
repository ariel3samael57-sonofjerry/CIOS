# Research DistroWatch OS Features to Borrow for CIOS

<!-- drafted by the CIOS dev queue (job #477, Muse); target was empty in the queue spec, so this lands at docs/research-distrowatch-os-features-to-borrow-for-cios.md following the research-doc convention -->
## Research: DistroWatch OS Features to Borrow for CIOS

### Overview
DistroWatch tracks hundreds of Linux and BSD distributions, their releases,
package managers, init systems, desktop environments, and default software.
It is a catalogue of OS design decisions that have already been tested in the
wild. This note lists the distribution features most worth borrowing for CIOS,
grouped by subsystem, with a short note on why each matters for a small,
self-evolving OS.

### Key Findings
- **Package management (apt, dnf, pacman, Nix/Guix).** The strongest idea
  to borrow is declarative, atomic package management: Nix/Guix treat the
  whole system as a pure function of a config file, so upgrades and
  rollbacks are atomic and reproducible. For CIOS, a content-addressed
  package store with atomic activation fits the self-evolving language work
  better than a mutable dpkg/rpm database.
- **Atomic / image-based updates (Fedora Atomic, openSUSE MicroOS, NixOS).**
  A/B root filesystems with atomic switching and rollback on boot failure.
  CIOS should keep a known-good image and only switch after the new image
  passes its own gate — the same discipline as the queue's host gate.
- **Init and service supervision (systemd, OpenRC, runit, s6).** systemd is
  the most complete but the heaviest. runit/s6 show that a small supervisor
  (a few hundred lines, one process per service, plain-text service dirs)
  is enough for an OS that boots a fixed set of daemons. Borrow the
  supervision model, not the whole daemon.
- **Filesystems (btrfs, ZFS, ext4).** btrfs/ZFS snapshots give cheap
  rollback and send/receive for updates — the storage half of atomic
  updates. Even without a full port, the snapshot-before-upgrade discipline
  is worth copying into the CIOS update flow.
- **Live media and installers (Calamares, Debian-Installer).** A live image
  that boots to a working desktop before installing, plus a small graphical
  installer that partitions and copies the live system. CIOS already builds
  an ISO; the borrow is the live-then-install flow and a guided partitioner.
- **Security defaults (SELinux, AppArmor, OpenBSD pledge/unveil).**
  Mandatory access control profiles per service and the OpenBSD idea of
  dropping privileges (pledge/unveil) after startup. For CIOS, a per-service
  capability whitelist is a better fit than full SELinux policy.
- **Release models (rolling vs point).** Rolling (Arch, openSUSE Tumbleweed)
  ships new software continuously; point releases (Debian, Ubuntu LTS) freeze
  and backport fixes. CIOS evolves continuously, so a rolling model with
  pinned, gated snapshots (a known-good tree, like the Dec 1 merge) matches
  better than a frozen release.
- **Editions and spins (Fedora Spins, Ubuntu flavours).** One base image with
  small per-use-case overlays (server, desktop, STEM, IoT). This maps
  directly onto the CIOS editions work (STEM and profession editions).
- **Hardware and firmware (fwupd/LVFS).** Firmware updates as a normal
  package operation through a vendor-neutral service. Worth borrowing once
  CIOS has a package story.

### Recommendations
- **Borrow first:** declarative/atomic package management (Nix-style store),
  A/B atomic updates with rollback, a small runit/s6-style supervisor, and
  snapshot-before-upgrade.
- **Borrow next:** per-service capability whitelists (pledge-style), a
  live-then-install ISO flow, and edition overlays on one base image.
- **Do not borrow:** the full systemd daemon, a mutable dpkg/rpm database,
  or a frozen point-release model — all three fight the way CIOS evolves.
- **Keep as a checklist:** when the CIOS installer, package manager, and
  update flow are designed, re-check each item here against the design and
  record which were adopted and which were deliberately skipped.
