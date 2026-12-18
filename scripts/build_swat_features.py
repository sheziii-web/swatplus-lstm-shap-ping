"""
Build an area-weighted daily feature table for one gauge catchment from SWAT+ output
(following Eq. 1 of Zhou et al., 2026, J. Hydrol. Reg. Stud. 64:103254).

Inputs (from a SWAT+ TxtInOut / Toolbox scenario folder):
  chandeg.con, rout_unit.con, aquifer.con   - connectivity and areas
  lsunit_wb_day.txt                         - daily landscape-unit water balance
  aquifer_day.txt                           - daily shallow-aquifer balance
  channel_sd_day.txt                        - daily channel output

Usage:
  python build_swat_features.py <txtinout_dir> <gauge_channel_gis_id> <out_csv>
"""
import sys, os
import numpy as np
import pandas as pd


def read_con(path):
    rows = []
    for line in open(path).read().splitlines()[2:]:
        t = line.split()
        has_out = len(t) > 14
        rows.append(dict(id=int(t[0]), gis=int(t[2]), area=float(t[3]),
                         otyp=t[13] if has_out else "none",
                         oid=int(t[14]) if has_out else -1))
    return pd.DataFrame(rows)


def upstream_channels(ch, gis_id):
    down = {c: (o if t == "sdc" else None) for c, t, o in zip(ch.id, ch.otyp, ch.oid)}
    target = dict(zip(ch.gis, ch.id))[gis_id]
    ups = set()
    for c in ch.id:
        x = c
        while x is not None:
            if x == target:
                ups.add(c)
                break
            x = down.get(x)
    return ups


def read_swat_table(path, cols):
    """Read a SWAT+ *_day.txt file keeping only the named columns (+ date and gis_id)."""
    with open(path) as f:
        f.readline()
        header = f.readline().split()
    idx = sorted(header.index(c) for c in ["yr", "mon", "day", "gis_id"] + cols)
    df = pd.read_csv(path, sep=r"\s+", skiprows=3, header=None, usecols=idx)
    df.columns = [header[i] for i in idx]
    for c in cols:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0.0)  # wetland HRUs can print NaN
    df["date"] = pd.to_datetime(dict(year=df.yr, month=df.mon, day=df.day))
    return df


def area_weighted(df, areas, cols):
    d = df.merge(areas.rename(columns={"gis": "gis_id"}), on="gis_id")
    w = d["area"]
    num = d[cols].multiply(w, axis=0).groupby(d["date"]).sum()
    return num.div(d.groupby("date")["area"].sum(), axis=0)


def main(txt, gauge_gis, out_csv):
    ch = read_con(os.path.join(txt, "chandeg.con"))
    ru = read_con(os.path.join(txt, "rout_unit.con"))
    aq = read_con(os.path.join(txt, "aquifer.con"))
    ups = upstream_channels(ch, gauge_gis)
    ru_up = ru[(ru.otyp == "sdc") & ru.oid.isin(ups)][["gis", "area"]]
    aq_up = aq[(aq.otyp == "sdc") & aq.oid.isin(ups)][["gis", "area"]]
    print(f"channels upstream: {len(ups)}, catchment area: {ru_up.area.sum()/100:.0f} km2, aquifers: {len(aq_up)}")

    lsu_cols = ["precip", "surq_gen", "latq", "perc", "et", "sw_ave", "pet"]
    lsu = read_swat_table(os.path.join(txt, "lsunit_wb_day.txt"), lsu_cols)
    F = area_weighted(lsu, ru_up, lsu_cols).rename(columns={"surq_gen": "surq", "sw_ave": "sw"})

    aq_cols = ["flo", "rchrg", "revap", "dep_wt"]
    aqu = read_swat_table(os.path.join(txt, "aquifer_day.txt"), aq_cols)
    G = area_weighted(aqu, aq_up, aq_cols)
    F["gwq"], F["aq_rchrg"], F["gw_revap"], F["dep_wt"] = G.flo, G.rchrg, G.revap, G.dep_wt

    cha = read_swat_table(os.path.join(txt, "channel_sd_day.txt"), ["flo_out"])
    F["Q_SWAT"] = cha[cha.gis_id == gauge_gis].set_index("date")["flo_out"]
    F.to_csv(out_csv, float_format="%.4f")
    print(f"wrote {out_csv}: {F.shape[0]} days x {F.shape[1]} features")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3])
