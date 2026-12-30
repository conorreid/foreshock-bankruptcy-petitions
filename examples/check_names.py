#!/usr/bin/env python3
"""Check company names against the Foreshock record of new US business bankruptcy petitions.

Usage:
    python3 check_names.py "Acme Steel Supply, LLC" "Northfield Foods Inc."

Free, no key. Names are matched and never stored or logged by the server.
"""
import json
import sys
import urllib.request

MCP = "https://foreshock.feraldaemon.com/mcp"


def call(name, arguments):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": name, "arguments": arguments}}).encode()
    req = urllib.request.Request(MCP, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    if "error" in out:
        raise SystemExit(out["error"].get("message", out["error"]))
    text = out["result"]["content"][0]["text"]
    if out["result"].get("isError"):
        raise SystemExit(text)
    return json.loads(text)


def main(names):
    if not names:
        raise SystemExit(__doc__)
    data = call("check_names", {"names": names[:25]})
    print(data["summary"])
    for m in data["matches"]:
        print(f"  {m['your_line']}  ->  {m['debtor_as_docketed']}  ({m['match']})")
        print(f"      {m['court']}  case {m['case_number']}  {m['filing']}  docketed {m['docketed']}")
        print(f"      {m['page']}")
    print()
    print(data["how_names_are_matched"])
    print(data["disclaimer"])


if __name__ == "__main__":
    main(sys.argv[1:])
