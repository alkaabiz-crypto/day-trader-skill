"""histdata 1-min loader -> UTC. Histdata stamps since ~2019 = Athens local time minus 7 h (memory: backtest-data-audit-rule,
DST_MISMATCH.md): so UTC = (stamp + 7 h) read as Europe/Athens. Returns DataFrame indexed by UTC with o h l c."""
import glob, zipfile, io, os, pandas as pd, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
def load(sym, mode="athens"):
    fr = []
    for f in sorted(glob.glob(f"{D}/hd/{sym}_*.zip")):
        z = zipfile.ZipFile(f); n = [x for x in z.namelist() if x.endswith(".csv")][0]
        fr.append(pd.read_csv(io.BytesIO(z.read(n)), sep=";", header=None, names=["t", "o", "h", "l", "c", "v"]))
    df = pd.concat(fr); t = pd.to_datetime(df.t, format="%Y%m%d %H%M%S")
    if mode == "athens":
        u = (t + pd.Timedelta(hours=7)).dt.tz_localize("Europe/Athens", ambiguous="NaT", nonexistent="NaT").dt.tz_convert("UTC")
    else:  # fixed EST (histdata's own claim)
        u = (t + pd.Timedelta(hours=5)).dt.tz_localize("UTC")
    df = df.assign(t=u.values).dropna(subset=["t"]).drop_duplicates("t").set_index("t").sort_index()
    df.index = df.index.tz_localize("UTC")
    return df[["o", "h", "l", "c"]]
if __name__ == "__main__":
    import sys
    for s in sys.argv[1:]:
        d = load(s); d.to_pickle(f"{D}/{s}.pkl"); print(s, len(d), d.index[0], d.index[-1])
