rust-toolchain:
	curl -fsSL $(RUST_URL) -o rust.tar.gz
	echo "$(RUST_SHA256)  rust.tar.gz" | sha256sum -c -
	tar -xzf rust.tar.gz
	rm rust.tar.gz
.PHONY: rust-toolchain
