checksum-install:
	curl -sSL https://static.rust-lang.org/rustup/release-keys.asc | gpg --import
	curl -sSL https://static.rust-lang.org/dist/channel-rust-stable.toml | \
		sha256sum -c - --ignore-missing
	cios-toolchain install --verify rust
.PHONY: checksum-install
