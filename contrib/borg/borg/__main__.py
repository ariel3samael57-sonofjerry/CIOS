"""Entry point for ``python -m borg``.

The previous contents were a CIOS lessons/design document written into
this file by a doc job (#1890), which made the module unimportable.
The real Borg CLI is repair-chain work (gate #1878 cleared 2026-12-06);
until it lands, running the package prints usage and exits nonzero.
"""

import sys


def main(argv=None):
    print("borg: CLI not yet implemented (Borg repair chain, gate #1878)",
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
