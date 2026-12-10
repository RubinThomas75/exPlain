"""Call one pipeline tool from the shell. Same functions the MCP server calls.

    python -m pipeline.cli create_project '{"project_id":"demo","title":"Demo"}'
"""

import json
import sys

from pipeline.mcp_server import call_tool


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) not in (1, 2):
        raise SystemExit("usage: python -m pipeline.cli TOOL [JSON]")
    arguments = json.loads(argv[1]) if len(argv) == 2 else {}
    try:
        result = call_tool(argv[0], arguments)
    except Exception as error:  # noqa: BLE001
        print(str(error), file=sys.stderr)
        return 1
    json.dump(result, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
