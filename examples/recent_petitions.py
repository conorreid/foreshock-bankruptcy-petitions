#!/usr/bin/env python3
"""List new US business bankruptcy petitions from the Foreshock record.

Usage:
    python3 recent_petitions.py --state Texas --days 7
    python3 recent_petitions.py --trade trucking --days 30 --limit 10
    python3 recent_petitions.py --court deb --days 30

A trade list is made by spelling only: a petition is listed when the debtor's name, as docketed, has one of
a fixed list of whole words. A court feed does not say what a company does.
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
    p.add_argument("--trade")
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--limit", type=int, default=25)
    a = p.parse_args()
    args = {"days": a.days, "limit": a.limit}
    for k in ("state", "court", "trade"):
        if getattr(a, k):
            args[k] = getattr(a, k)
    data = call("recent_petitions", args)
    print(data["summary"])
    for c in data["petitions"]:
        print(f"  {c['docketed'] or '':25}  {c['debtor_as_docketed']}  |  {c['court']}  {c['case_number']}  {c['filing']}")
        print(f"      {c['page']}")
    if data.get("courts_not_read"):
        print()
        print("Courts in scope that are not read (a filing there is not recorded):")
        for r in data["courts_not_read"]:
            print(f"  {r['code']}  {r['court']}  ({r['feed']})")
    print()
    print(data["note"])
    print(data["disclaimer"])


if __name__ == "__main__":
    main()
