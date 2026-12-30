#!/usr/bin/env python3
"""Which US bankruptcy courts does Foreshock read once an hour, as the reader saw them?

Usage:
    python3 coverage.py
    python3 coverage.py --state Delaware
    python3 coverage.py --court txsb

Call this before you say that a company has not filed: a court that is not covered produces no record.
"""
import argparse
import json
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


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--state")
    p.add_argument("--court")
    a = p.parse_args()
    args = {k: getattr(a, k) for k in ("state", "court") if getattr(a, k)}
    data = call("coverage", args)
    print(data["summary"])
    for c in data["courts"]:
        print(f"  {c['code']:6} {c['court']:52} {c['feed']:44} petitions recorded: {c['business_petitions_recorded']}")
    print()
    print(data["note"])
    print(data["disclaimer"])


if __name__ == "__main__":
    main()
