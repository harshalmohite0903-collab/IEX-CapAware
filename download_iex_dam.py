"""Download IEX India Day-Ahead Market (DAM) market snapshot, 15-min blocks,
month by month, from the public IEX website, and save as CSV.

Usage: python download_iex_dam.py <out_dir> [start YYYY-MM] [end YYYY-MM-DD]
Columns: Date, Hour, TimeBlock, PurchaseBid_MW, SellBid_MW, MCV_MW,
         FinalScheduledVolume_MW, MCP_Rs_MWh
"""
import calendar, csv, datetime as dt, html as htmlmod, os, re, sys, time, urllib.request

BASE = ("https://www.iexindia.com/market-data/day-ahead-market/market-snapshot"
        "?interval=ONE_FOURTH_HOUR&dp=SELECT_RANGE&showGraph=false&toDate={to}&fromDate={fr}")
HDR = ["Date", "Hour", "TimeBlock", "PurchaseBid_MW", "SellBid_MW", "MCV_MW",
       "FinalScheduledVolume_MW", "MCP_Rs_MWh", "Congestion"]
TR = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S)
TD = re.compile(r"<td[^>]*>(.*?)</td>", re.S)
TAG = re.compile(r"<[^>]+>")
DATE = re.compile(r"^\d{2}-\d{2}-\d{4}$")
BLOCK = re.compile(r"^\d{2}:\d{2} - \d{2}:\d{2}$")


def fetch(fr, to):
    url = BASE.format(fr=fr.strftime("%d-%m-%Y"), to=to.strftime("%d-%m-%Y"))
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (academic research data download)"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            print("   retry", attempt + 1, repr(e), flush=True)
            time.sleep(10 * (attempt + 1))
    raise RuntimeError("failed " + url)


REC = re.compile(r'\{"date":"(\d{2}-\d{2}-\d{4})","period":"(\d{2}:\d{2} - \d{2}:\d{2})",'
                 r'"purchase_bid":"([^"]*)","sell_bid":"([^"]*)","mcv":"([^"]*)",'
                 r'"final_scheduled_volume":"([^"]*)","mcp":"([^"]*)"(?:,"congestion":"([^"]*)")?')


def parse(page):
    """The full table for the requested range is embedded as JSON in the
    Next.js payload (the visible HTML table shows only the first page)."""
    txt = page.replace('\\"', '"')
    rows, seen = [], set()
    for m in REC.finditer(txt):
        d, blk, pb, sb, mcv, fsv, mcp, cong = m.groups()
        if (d, blk) in seen:
            continue
        seen.add((d, blk))
        hour = int(blk[:2]) + 1
        rows.append([d, hour, blk] + [v.replace(",", "") for v in (pb, sb, mcv, fsv, mcp)] + [cong or ""])
    return rows


REC_H = re.compile(r'\{"date":"(\d{2}-\d{2}-\d{4})","hour":"(\d{1,2})",'
                   r'"purchase_bid":"([^"]*)","sell_bid":"([^"]*)","mcv":"([^"]*)",'
                   r'"final_scheduled_volume":"([^"]*)","mcp":"([^"]*)","weighted_mcp":"([^"]*)"')
HDR_H = ["Date", "Hour", "PurchaseBid_MWh", "SellBid_MWh", "MCV_MWh",
         "FinalScheduledVolume_MWh", "MCP_Rs_MWh", "WeightedMCP_Rs_MWh"]


def parse_hourly(page):
    txt = page.replace('\\"', '"')
    rows, seen = [], set()
    for m in REC_H.finditer(txt):
        g = m.groups()
        if (g[0], g[1]) in seen:
            continue
        seen.add((g[0], g[1]))
        rows.append([g[0], int(g[1])] + [v.replace(",", "") for v in g[2:]])
    return rows


def main():
    global BASE, HDR, parse
    if "--hourly" in sys.argv:
        sys.argv.remove("--hourly")
        BASE = BASE.replace("ONE_FOURTH_HOUR", "ONE_HOUR")
        HDR, parse, per_day, tag = HDR_H, parse_hourly, 24, "1h"
    else:
        per_day, tag = 96, "15min"
    out = sys.argv[1]
    start = dt.date.fromisoformat((sys.argv[2] if len(sys.argv) > 2 else "2023-01") + "-01")
    end = dt.date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else dt.date.today()
    os.makedirs(out, exist_ok=True)
    allrows = []
    d = start
    while d <= end:
        last = dt.date(d.year, d.month, calendar.monthrange(d.year, d.month)[1])
        to = min(last, end)
        fn = os.path.join(out, f"IEX_DAM_{tag}_{d:%Y_%m}.csv")
        if os.path.exists(fn) and to == last:
            with open(fn, newline="") as f:
                rows = list(csv.reader(f))[1:]
            print(f"{d:%Y-%m} cached {len(rows)} rows", flush=True)
        else:
            rows = parse(fetch(d, to))
            exp = ((to - d).days + 1) * per_day
            print(f"{d:%Y-%m} {len(rows)} rows (expected {exp})", flush=True)
            with open(fn, "w", newline="") as f:
                w = csv.writer(f); w.writerow(HDR); w.writerows(rows)
            time.sleep(3)
        allrows += rows
        d = last + dt.timedelta(days=1)
    with open(os.path.join(out, f"IEX_DAM_{tag}_ALL.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(HDR); w.writerows(allrows)
    print("TOTAL rows", len(allrows), flush=True)


if __name__ == "__main__":
    main()
