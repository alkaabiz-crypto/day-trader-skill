import urllib.request, os, sys, io, zipfile, csv, datetime as dt, concurrent.futures as cf
OUT = sys.argv[1]; coins = sys.argv[2].split(",")
def get(a):
    c, d = a; s = c + "USDT"
    u = "https://data.binance.vision/data/futures/um/daily/metrics/%s/%s-metrics-%s.zip" % (s, s, d)
    for k in range(3):
        try:
            z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(u, timeout=30).read())); txt = z.read(z.namelist()[0]).decode()
            R = [r for r in csv.reader(io.StringIO(txt)) if r and r[0][:2] == "20"]
            if not R: return None
            def col(i): return [float(r[i]) for r in R if r[i] not in ("", "nan")]
            oi = col(3); tt = col(4); ttp = col(5); ls = col(6); tk = col(7)
            m = lambda x: sum(x) / len(x) if x else ""
            return (c, d, oi[-1] if oi else "", m(tt), m(ttp), m(ls), m(tk), len(R))
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
        except Exception: pass
    return None
days = []; d = dt.date(2021, 12, 1)
while d <= dt.date(2026, 11, 29): days.append(d.isoformat()); d += dt.timedelta(days=1)
for c in coins:
    fn = os.path.join(OUT, c + ".csv")
    if os.path.exists(fn): continue
    with cf.ThreadPoolExecutor(24) as ex: rows = [r for r in ex.map(get, [(c, x) for x in days]) if r]
    with open(fn, "w") as f:
        w = csv.writer(f); w.writerow(["coin", "date", "oi_value_last", "top_acct_ls", "top_pos_ls", "all_ls", "taker_ratio", "n5m"]); w.writerows(rows)
    print(c, len(rows), flush=True)
