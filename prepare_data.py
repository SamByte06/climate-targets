"""
prepare_data.py  -  run ONCE before starting the app.

Rebuilds the tables from your final Colab notebook out of the two raw CSVs and
saves small files into ./data. The Streamlit app only reads ./data, so the demo
starts instantly and never trains anything.

    python prepare_data.py

Logic is copied from the notebook cells (panel, clean GHG targets, firm-level
test, event study, targets already due, future targets, clusters).
Licence note: cusip6 and the tru_ columns are CC BY-NC (academic use only).
"""
import os
import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data")
os.makedirs(OUT, exist_ok=True)

FIRM_FILE = os.path.join(HERE, "Corporate_Climate_Targets_Project_firm_year_1Sep2026.csv")
TARGET_FILE = os.path.join(HERE, "Corporate_Climate_Targets_Project_target_firm_year_1Sep2026_external.csv")
E = "tru_ghg_s1_s2_abs_idx_noout"

cy = pd.read_csv(FIRM_FILE, low_memory=False, dtype={"cusip6": str})
cyt = pd.read_csv(TARGET_FILE, low_memory=False, dtype={"cusip6": str})
print("Loaded", cy.shape, cyt.shape)


# ---------- reported vs estimated flag ----------
def disclosed(s):
    s = s.astype(str).str.upper()
    bad = s.str.contains("ESTIMATE|EXTRAPOLAT|REJECT|MODEL")
    return ~bad & (s != "NAN")


cy["reported"] = disclosed(cy.tru_s1_source) & disclosed(cy.tru_s2_source)
cy["ntarget"] = pd.to_numeric(cy.ntarget, errors="coerce")

# ---------- 1. balanced panel 2016-2024 ----------
p = cy[cy.year.between(2016, 2024)].dropna(subset=[E])
keep = p.groupby("cusip6").year.nunique()
keep = keep[keep == 9].index
panel = p[p.cusip6.isin(keep)][["cusip6", "firmname_latest", "industry14title",
                                "year", E, "hastarget"]].rename(columns={E: "emis"})
panel = panel.sort_values(["cusip6", "year"])
panel["log_emis"] = np.log(panel.emis)
print("Panel", panel.shape, "firms", panel.cusip6.nunique())      # 15948, 1772

# ---------- 2. clean GHG % targets ----------
t = cyt.dropna(subset=["target_id"]).copy()
for c in ["targetamount", "baseyear", "targetyear", "commitmentyear"]:
    t[c] = pd.to_numeric(t[c], errors="coerce")
tg = t[(t.unit.astype(str).str.strip() == "%")
       & (t.category.astype(str).str.strip().str.upper() == "ABSOLUTE")
       & (t.targettype.astype(str).str.strip() == "GHG REDUCTION")
       & (t.targetamount >= -1) & (t.targetamount < 0)
       & t.baseyear.notna() & t.targetyear.notna()]
tg = tg.drop_duplicates(["cusip6", "commitmentyear", "targetyear", "baseyear", "targetamount"])
tg = tg[tg.cusip6.isin(keep)]
print("Usable GHG targets", len(tg))                                # 1849

# ---------- 3. firm-level (with vs without target) ----------
w = panel.pivot_table(index="cusip6", columns="year", values="log_emis")
firm = panel.drop_duplicates("cusip6").set_index("cusip6")[["firmname_latest", "industry14title"]].copy()
firm["chg"] = (w[2024] - w[2016]) * 100
ht = panel.copy()
ht["hastarget"] = pd.to_numeric(ht.hastarget, errors="coerce")
firm["has_target"] = ht.groupby("cusip6").hastarget.max()
firm = firm.dropna(subset=["chg", "has_target"])
firm["has_target"] = firm.has_target.astype(int)

# ---------- 4. clusters ----------
yrs = list(range(2016, 2025))
share_rep = cy[cy.year.between(2016, 2024)].groupby("cusip6").reported.mean()
X = pd.DataFrame(index=w.index)
X["slope"] = np.polyfit(yrs, w[yrs].T.values, 1)[0] * 100
X["volatility"] = w[yrs].diff(axis=1).std(axis=1) * 100
X["total_change"] = (w[2024] - w[2016]) * 100
Xc = X.clip(X.quantile(0.01), X.quantile(0.99), axis=1)
Z = StandardScaler().fit_transform(Xc)
km = KMeans(n_clusters=3, n_init=10, random_state=42).fit(Z)
X["cluster"] = km.labels_
# name groups by their median trend so labels do not depend on KMeans numbering
order = X.groupby("cluster").slope.median().sort_values()
names3 = {order.index[0]: "Falling", order.index[1]: "Stable", order.index[2]: "Rising"}
X["group"] = X.cluster.map(names3)
firm = firm.join(X[["slope", "volatility", "total_change", "group"]])
firm["reported_share"] = firm.index.map(share_rep).fillna(0)
print(firm.group.value_counts())

# ---------- 5. targets already due ----------
em = cy.set_index(["cusip6", "year"])[E]
em = em[~em.index.duplicated()]
yes = ["1", "1.0", "yes", "y", "true", "x"]


def scope12(df):
    s1 = df.scope1.astype(str).str.strip().str.lower().isin(yes)
    s2 = df.scope2.astype(str).str.strip().str.lower().isin(yes)
    return df[s1 | s2].copy()


d = scope12(tg[tg.targetyear <= 2024])
d["base_em"] = [em.get((c, int(y)), np.nan) for c, y in zip(d.cusip6, d.baseyear)]
d["tgt_em"] = [em.get((c, int(y)), np.nan) for c, y in zip(d.cusip6, d.targetyear)]
d = d.dropna(subset=["base_em", "tgt_em"])
d = d[d.targetyear > d.baseyear]
d["actual"] = d.tgt_em / d.base_em - 1
d["met"] = d.actual <= d.targetamount
d["difficulty"] = -d.targetamount
print("Due & checkable", len(d), "share met", round(d.met.mean() * 100, 1))   # 191, 55.5

# ---------- 6. future targets ----------
f = scope12(tg[tg.targetyear > 2024])


def latest(c):
    for y in (2024, 2023):
        v = em.get((c, y), np.nan)
        if pd.notna(v):
            return y, v
    return np.nan, np.nan


lv = [latest(c) for c in f.cusip6]
f["last_year"] = [x[0] for x in lv]
f["last_em"] = [x[1] for x in lv]
f["base_em"] = [em.get((c, int(y)), np.nan) for c, y in zip(f.cusip6, f.baseyear)]
f = f.dropna(subset=["base_em", "last_em"])
f = f[f.baseyear < f.last_year]
f["actual"] = f.last_em / f.base_em - 1
share = (f.last_year - f.baseyear) / (f.targetyear - f.baseyear)
f["required"] = f.targetamount * share
f["on_path"] = f.actual <= f.required
f["achieved"] = f.actual <= f.targetamount
dl = panel.groupby("cusip6").log_emis.diff().dropna()
SIGMA = float(1.4826 * np.median(np.abs(dl - np.median(dl))))
tgt = f.targetamount.clip(lower=-0.95)
need = np.log(1 + tgt) - np.log(1 + f.actual)
f["prob"] = norm.cdf(need / (SIGMA * np.sqrt(f.targetyear - f.last_year)))
f["horizon"] = pd.cut(f.targetyear, [2024, 2029, 2030, 2049, 2100],
                      labels=["2025-29", "2030", "2031-49", "2050+"]).astype(str)
print("Future", len(f), "sigma", round(SIGMA, 3), "on path", round(f.on_path.mean() * 100, 1),
      "median prob", round(f.prob.median() * 100, 1))                # 1051, .172, 47.6, 13.5

# ---------- 7. event study ----------
c2 = cy[["cusip6", "year", E]].dropna().copy()
c2["lg"] = np.log(c2[E])
nt = cy.groupby("cusip6").ntarget.max()
first = cy[cy.ntarget > 0].groupby("cusip6").year.min()
never = nt[nt == 0].index
treated = c2[c2.cusip6.isin(first.index)].copy()
treated["first"] = treated.cusip6.map(first)
rng = np.random.default_rng(1)
fake = pd.Series(rng.choice(first.values, len(never)), index=never)
placebo = c2[c2.cusip6.isin(never)].copy()
placebo["first"] = placebo.cusip6.map(fake)


def event(df):
    df = df.copy()
    df["k"] = df.year - df["first"]
    df = df[df.k.between(-5, 5)]
    ref = df[df.k == -1].set_index("cusip6").lg
    df = df[df.cusip6.isin(ref.index)]
    df["rel"] = (df.lg - df.cusip6.map(ref)) * 100
    return df


T, P = event(treated), event(placebo)
es = pd.DataFrame({"Companies with a target": T.groupby("k").rel.median(),
                   "Placebo (no target)": P.groupby("k").rel.median(),
                   "n_target": T.groupby("k").cusip6.nunique(),
                   "n_placebo": P.groupby("k").cusip6.nunique()})
print(es.round(1).loc[[-3, -1, 3, 5]])

# ---------- save ----------
panel.to_csv(f"{OUT}/panel.csv", index=False)
firm.reset_index().to_csv(f"{OUT}/firm.csv", index=False)
d.to_csv(f"{OUT}/targets_due.csv", index=False)
f.to_csv(f"{OUT}/targets_future.csv", index=False)
es.reset_index().to_csv(f"{OUT}/event_study.csv", index=False)

# slim firm-year table for the company explorer (all 2,986 companies)
fy = cy[["cusip6", "firmname_latest", "industry14title", "year", E, "reported", "ntarget"]].copy()
fy = fy.rename(columns={E: "emis"})
fy = fy.merge(firm[["group"]].reset_index(), on="cusip6", how="left")
fy.to_csv(f"{OUT}/firm_year.csv", index=False)
pd.Series({"sigma": SIGMA}).to_json(f"{OUT}/sigma.json")
print("Saved to", OUT)
