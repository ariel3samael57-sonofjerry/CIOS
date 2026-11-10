# Toolchain

One binary: `rept`.

    rept run   file.rep
    rept run   --jit file.rep
    rept run   --connect <addr> file.rep
    rept build file.rep -o out
    rept check file.rep
    rept check --strict file.rep
    rept fmt   file.rep
    rept fmt   -w file.rep
    rept repl
    rept serve <port>
    rept lsp