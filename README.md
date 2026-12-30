# Foreshock: new US business bankruptcy petitions, as an MCP server and Atom feeds

Free, read-only, no key. Foreshock reads the public RSS feeds of US bankruptcy courts once an hour and keeps
the petitions filed by or against **companies** (a debtor is kept only when its name carries a legal form such
as LLC, Inc., Corp., Ltd., LP, LLP, PLLC, P.C.). Cases filed by people are counted and dropped before anything
is stored.

- **Hosted MCP server (Streamable HTTP, no auth):** `https://foreshock.feraldaemon.com/mcp`
- **How to connect, and what an answer looks like:** https://foreshock.feraldaemon.com/connect
- **Official MCP Registry:** `com.feraldaemon/foreshock` (1.0.0)
- **Glama connector:** https://glama.ai/mcp/connectors/com.feraldaemon/foreshock
- **Free name check (up to 25 names, no sign-up):** https://foreshock.feraldaemon.com/check
- **Coverage, court by court (what the reader saw):** https://foreshock.feraldaemon.com/coverage
- **Method, limits and sources:** https://foreshock.feraldaemon.com/method

Foreshock is a private monitoring service by Feral Daemon. It is not a court, a credit bureau or a law firm,
and nothing here is legal or credit advice. It restates entries in the courts' public feeds and matches them
to names by spelling. It does not confirm that a debtor is the company you know, and it does not cover every
court. Check the court's docket before you act.

---

## 1. Add the MCP server to an assistant

**Claude Code**

```bash
claude mcp add --transport http foreshock https://foreshock.feraldaemon.com/mcp
```

**Cursor / Claude Desktop / any client that takes a remote MCP server**

```json
{
  "mcpServers": {
    "foreshock": {
      "url": "https://foreshock.feraldaemon.com/mcp"
    }
  }
}
```

The server speaks protocol versions 2025-03-26 to 2026-07-28, keeps no session, and answers `initialize`
anonymously. One connection can make 60 tool calls an hour.

### The three tools

| Tool | Takes | Returns |
|---|---|---|
| `check_names` | `names`: 1 to 25 company names | Each name that matches a recorded petition, with the match strength (`strong` or `possible`), the debtor as docketed, court, case number, chapter, docketed time, case page and court docket link |
| `recent_petitions` | `state`, `court`, `days` (1–30, default 7), `trade` (one of 11 word lists), `limit` (1–100, default 25) | Newest business petitions in scope, plus `courts_not_read` so an empty list is not taken for an all-clear |
| `coverage` | `state` or `court` (optional) | Which of the 94 US bankruptcy courts are read once an hour, which have a feed that shows no petition, and which are not covered |

Every answer carries the note that a match is by name only, the courts in scope that are not read, and the
disclaimer. The server tells the assistant to state the facts of the feed entry and nothing more: no reason
for a filing, no opinion about a company, no deadline.

### Plain JSON-RPC, no handshake needed

```bash
curl -s https://foreshock.feraldaemon.com/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"recent_petitions","arguments":{"days":7,"limit":2}}}'
```

```json
{
  "summary": "80 business petitions docketed in the last 7 days, all courts: 68 of 94 courts in scope read hourly. The newest 2 are returned.",
  "total": 80,
  "returned": 2,
  "petitions": [
    {
      "debtor_as_docketed": "Example Fabrication LLC",
      "court": "US Bankruptcy Court, Southern District of California",
      "court_code": "casb",
      "state": "California",
      "case_number": "26-05513-7",
      "filing": "Voluntary petition, Chapter 7",
      "docket_entry": "Voluntary Petition (Chapter 7) (fee) - case upload",
      "docketed": "2026-12-30T01:53:34+00:00",
      "first_read_by_foreshock": "2026-12-30T02:59:26+00:00",
      "page": "https://foreshock.feraldaemon.com/go/mcp/recent?to=/case/casb/476747/example-fabrication-llc",
      "court_docket": "https://ecf.casb.uscourts.gov/cgi-bin/DktRpt.pl?476747"
    }
  ],
  "courts_not_read": [],
  "record": { "courts_read_hourly": 68, "courts_total": 94, "business_petitions": 286, "first_day": "14 December 2026" },
  "disclaimer": "Foreshock is a private monitoring service. It is not a court, a credit bureau or a law firm, and nothing here is legal or credit advice."
}
```

(The example above is trimmed to one row and the debtor name is a placeholder; the live answer names the
debtor as docketed in the court's feed.)

### Runnable examples

No dependencies, Python 3.9+:

```bash
python3 examples/check_names.py "Acme Steel Supply, LLC" "Northfield Foods Inc."
python3 examples/recent_petitions.py --state Texas --days 7
python3 examples/recent_petitions.py --trade trucking --days 30 --limit 10
python3 examples/coverage.py --state Delaware
```

- [`examples/check_names.py`](examples/check_names.py)
- [`examples/recent_petitions.py`](examples/recent_petitions.py)
- [`examples/coverage.py`](examples/coverage.py)

---

## 2. Atom feeds (for a feed reader, Slack's RSS app, or n8n)

| Feed | URL |
|---|---|
| All covered courts | `https://foreshock.feraldaemon.com/cases/feed.xml` |
| One state | `https://foreshock.feraldaemon.com/cases/state/<state>/feed.xml` (e.g. `/cases/state/texas/feed.xml`) |
| One court | `https://foreshock.feraldaemon.com/cases/court/<code>/feed.xml` (e.g. `/cases/court/deb/feed.xml`) |
| One word list | `https://foreshock.feraldaemon.com/cases/trade/<slug>/feed.xml` (e.g. `/cases/trade/trucking/feed.xml`) |

Each feed holds the newest 50 business petitions in scope, with the disclaimer in every entry. The trade
lists are made by **spelling only**: a petition is listed when the debtor's name, as docketed, has one of a
fixed list of whole words (trucking and freight, restaurants and food service, construction and contracting,
health care, farms and ranches, wholesale and supply, manufacturing and metalwork, auto trade, aviation and
aerospace, oil, gas and energy, real estate). A court feed does not say what a company does, and a company
with none of the words is not on the list.

### n8n workflow

[`n8n/foreshock-watch.json`](n8n/foreshock-watch.json) is an importable n8n workflow: an RSS Read node on a
feed above, a Filter node on a word in the title, and a Slack (or any webhook) node. Import it in n8n
(**Workflows → Import from File**), pick the feed, set the word, connect your Slack credential.

---

## 3. What the record is, and what it is not

- **Source:** the bankruptcy courts' own public RSS feeds, one request per court per hour and nothing else.
  No docket pages, no documents, no PACER login, no scraping of claims agents' sites.
- **Coverage is what the reader saw.** `/coverage` and every "N of 94 courts" figure come from the reader's
  own last attempt per court. A court with no usable public feed is listed as not covered, and a filing there
  produces nothing. Foreshock does not search PACER.
- **Companies only.** A debtor is kept only when its name carries a clear legal form. People, joint filers, a
  person "dba" a trade name, trusts and estates are counted and dropped before anything is stored.
- **Facts from the feed only, and no deadlines.** A page, email or answer states what one feed entry says:
  debtor as docketed, court, case number, chapter, kind of petition, time docketed. No deadline (reclamation,
  503(b)(9), bar date, anything) is computed or stated. The law appears only as quotation with its link.
- **Matching is by name, by fixed rules, and says so.** No model calls. Every match is `strong` or
  `possible` and carries "Name match only; confirm on the docket." A feed gives no address and no tax number.
- **What is kept from a call:** the time, the tool, how many names were sent and how many matched, the name
  the assistant's software gives for itself, and a salted hash of the network address. Names sent to
  `check_names` are matched and never stored or logged. See https://foreshock.feraldaemon.com/privacy.

## 4. A question is not a watch

The MCP server answers when it is asked. It does not keep your list and it sends no email. To get an email
when a company on your customer list is named in a new petition, start a watch: 30 days free for up to 250
names, no card, then $49 a month (250 names) or $149 a month (2,500 names).

- Start a watch: https://foreshock.feraldaemon.com/go/github/start?to=/start
- Check a few names first: https://foreshock.feraldaemon.com/go/github/check?to=/check
- Connect page: https://foreshock.feraldaemon.com/go/github/readme?to=/connect
- All feeds: https://foreshock.feraldaemon.com/go/github/feed?to=/cases

## 5. For suppliers outside the US

The same service and the same limits, explained in English, Deutsch, Italiano, Français and Español:
https://foreshock.feraldaemon.com/exporters

## License

The examples and the n8n workflow in this repository are released under the MIT license. The hosted service
and its record are offered as they are: they can be slow or away for a while, and a paid watch does not depend
on them.
