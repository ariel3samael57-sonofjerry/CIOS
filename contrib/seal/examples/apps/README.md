# SEAL 3.5.0 reference applications

## http_server.seal
Minimal TCP HTTP/1.0 echo server on port 8080.

```sh
python3 sealc.py run examples/apps/http_server.seal
# or
python3 sealc.py compile examples/apps/http_server.seal -o httpd --release
./httpd
```

## cli_tool.seal
Command-line tool with subcommands (hello, time, env).

```sh
python3 sealc.py run examples/apps/cli_tool.seal hello
python3 sealc.py run examples/apps/cli_tool.seal time
python3 sealc.py run examples/apps/cli_tool.seal env PATH
```
