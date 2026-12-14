install-ts:
	curl -fsSL https://registry.npmjs.org/typescript/-/typescript-5.4.5.tgz -o /tmp/ts.tgz
	echo "c6e1e5e8e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5  /tmp/ts.tgz" | sha256sum -c
	tar -xzf /tmp/ts.tgz -C $(PREFIX)/lib --strip-components=1
