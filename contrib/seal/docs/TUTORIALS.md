# SEAL tutorials (3.5.0)

Three walkthroughs: hello, packages, network. The same three also
exist as a static HTML site in `docs/site/` — open
`docs/site/index.html` in a browser. All commands run from
`contrib/seal/`.

## 1. Hello — basics and compile

Write `hello.seal`:

```seal
fn main() -> Unit {
    print("Hello, SEAL");
}
```

Run it in the interpreter, check it, then compile it natively:

```sh
python3 sealc.py run hello.seal
python3 sealc.py check hello.seal   # OK: hello.seal passed SEAL 3.5 checks
python3 sealc.py compile hello.seal -o hello --release
./hello
```

Try the other tools on the same file:

```sh
python3 sealc.py tokens hello.seal  # lexer output
python3 sealc.py fmt hello.seal     # format in place
python3 sealc.py repl               # interactive session; :quit to leave
```

See `examples/hello.seal`, `examples/conditionals.seal`,
`examples/functions.seal`, `examples/structs.seal`.

## 2. Packages — Seal.toml, deps, pub

Create a project:

```sh
python3 sealc.py project init -C myapp --name myapp
```

This writes `myapp/Seal.toml` and `myapp/src/main.seal`:

```toml
# SEAL project
name = "myapp"
version = "0.1.0"
entry = "src/main.seal"
sources = []
deps = []
output = "target/myapp"
```

Add a library package as a dependency and use its `pub` functions:

```sh
python3 sealc.py pkg add ../pkg_lib -C myapp
python3 sealc.py project check -C myapp
python3 sealc.py project build -C myapp
./myapp/target/myapp
```

Remember the visibility rule: only `pub fn` is callable from another
file or package — a plain `fn` stays in its defining file (see
`docs/MODULES.md`). Try calling a private helper from `main.seal`
and watch the checker refuse.

See `examples/project/`, `examples/pkg_app/` + `examples/pkg_lib/`,
`examples/pkg_priv/`.

## 3. Network — TCP and HTTP

SEAL's network builtins return `Result` values — match `Ok`/`Err`
(see `docs/ERRORS.md`). A TCP echo round-trip, server in a thread
(`examples/net_echo.seal`):

```seal
fn serve_once() -> Unit {
    let lr = tcp_listen(18765);
    match lr {
        Ok(listener) => {
            let ar = tcp_accept(listener);
            match ar {
                Ok(client) => {
                    let msg = tcp_recv(client, 64);
                    tcp_send(client, str_format("echo:{}", msg));
                    tcp_close(client);
                    tcp_close(listener);
                }
                Err(msg) => { print(msg); }
            }
        }
        Err(msg) => { print(msg); }
    }
}

fn main() -> Unit {
    let server = thread_spawn(serve_once);
    thread_sleep_ms(100);
    let cr = tcp_connect("127.0.0.1", 18765);
    match cr {
        Ok(sock) => {
            tcp_send(sock, "ping");
            print(tcp_recv(sock, 64));   // echo:ping
            tcp_close(sock);
        }
        Err(msg) => { print(msg); }
    }
    thread_join(server);
}
```

```sh
python3 sealc.py run examples/net_echo.seal
python3 sealc.py compile examples/net_echo.seal -o echo --release
```

HTTP GET works the same way in both backends
(`examples/http_native.seal`):

```seal
fn main() -> Unit {
    match http_get("http://example.com/") {
        Ok(body) => { print(str_slice(body, 0, 40)); }
        Err(msg) => { print(msg); }
    }
}
```

See also `examples/apps/http_server.seal` (a minimal HTTP/1.0
server on port 8080) and `examples/native_tcp.seal`.
