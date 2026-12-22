"""Corporate Climate Targets - Streamlit dashboard. Run: streamlit run app.py"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Corporate Climate Targets", page_icon="🌍", layout="wide")

DATA_DIR = Path(__file__).resolve().parent / "data"

GREEN = "#2e7d46"
RED = "#d63d35"
AMBER = "#e8a33d"
BLUE = "#3b7dd8"
GREY = "#8a94a3"
SAGE = "#b7c4b8"
GROUP_COLORS = {"Falling": GREEN, "Stable": GREY, "Rising": RED}

CUSTOM_CSS = """
<style>
.stApp {
    background-color: #f7faf7;
    background-image: radial-gradient(circle at 96% 4%, rgba(46, 125, 70, 0.10) 0%, rgba(46, 125, 70, 0.03) 22%, transparent 45%);
}
header[data-testid="stHeader"] {background: transparent;}
#MainMenu, footer {visibility: hidden;}
.block-container {
    padding-top: 1.3rem;
    padding-bottom: 2rem;
    max-width: 1280px;
}

section[data-testid="stSidebar"] {
    background-color: #fcfdfc;
    border-right: 1px solid #e6ede6;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 160 160' opacity='0.09'%3E%3Cpath d='M25 145 C25 90, 75 45, 130 35 C120 95, 75 135, 25 145 Z' fill='%232e7d46'/%3E%3Cpath d='M10 155 C15 115, 45 85, 85 80 C80 120, 48 148, 10 155 Z' fill='%2363a375'/%3E%3C/svg%3E");
    background-repeat: no-repeat;
    background-position: left bottom;
    background-size: 150px 150px;
}
section[data-testid="stSidebar"] .block-container {padding-top: 1.5rem;}
.sidebar-brand {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    padding-bottom: 14px;
    margin-bottom: 14px;
    border-bottom: 1px solid #d9e6db;
}
.sidebar-brand-title {
    font-size: 20px;
    font-weight: 800;
    color: #161b18;
    margin-top: 6px;
}
section[data-testid="stSidebar"] button {
    width: 100%;
    justify-content: flex-start !important;
    border-radius: 10px !important;
    padding: 0.55rem 0.9rem !important;
    font-weight: 500 !important;
    font-size: 14px !important;
    margin-bottom: 2px;
    transition: all 0.15s ease;
}
section[data-testid="stSidebar"] button[kind="primary"] {
    background-color: #2e7d46 !important;
    border-color: #2e7d46 !important;
    color: #ffffff !important;
    font-weight: 600 !important;
    box-shadow: 0 2px 6px rgba(46, 125, 70, 0.22);
}
section[data-testid="stSidebar"] button[kind="secondary"] {
    background-color: transparent !important;
    border: none !important;
    color: #3f4a43 !important;
}
section[data-testid="stSidebar"] button[kind="secondary"]:hover {
    background-color: #edf5ee !important;
    color: #1f5c32 !important;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #ffffff;
    border: 1px solid #e5ece6 !important;
    border-radius: 16px !important;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.03);
    padding: 14px 16px 8px 16px;
}

.page-title {
    font-size: 32px;
    font-weight: 800;
    color: #151b17;
    margin: 0 0 6px 0;
    letter-spacing: -0.02em;
}
.accent-line {
    width: 84px;
    height: 3px;
    background: linear-gradient(90deg, #2e7d46 0%, rgba(46, 125, 70, 0.12) 100%);
    border-radius: 2px;
    margin-bottom: 12px;
}
.finding-banner {
    background: #eef7f0;
    border-left: 4px solid #2e7d46;
    border-radius: 10px;
    padding: 12px 16px;
    font-size: 18px;
    font-weight: 700;
    color: #151b17;
    margin-bottom: 14px;
}

.kpi-card {
    display: flex;
    align-items: center;
    gap: 12px;
    background: #ffffff;
    border: 1px solid #e5ece6;
    border-radius: 14px;
    padding: 14px 16px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.03);
    height: 108px;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}
.kpi-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(46, 125, 70, 0.09);
}
.kpi-icon {
    width: 42px;
    height: 42px;
    min-width: 42px;
    border-radius: 50%;
    background: #e8f3ea;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 19px;
}
.kpi-label {font-size: 12.5px; color: #556159; font-weight: 500;}
.kpi-value {font-size: 19px; font-weight: 800; color: #151b17; line-height: 1.25; white-space: nowrap;}
.kpi-sub {font-size: 11.5px; color: #6c7870; margin-top: 2px;}

.verdict-card {
    background: #ffffff;
    border: 1px solid #e5ece6;
    border-radius: 12px;
    padding: 12px 14px;
    margin-bottom: 10px;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.02);
    transition: transform 0.15s ease;
}
.verdict-card:hover {transform: translateY(-1px);}
.verdict-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
    color: #ffffff;
    margin-bottom: 6px;
}

.limit-card {
    background: #ffffff;
    border: 1px solid #e5ece6;
    border-radius: 12px;
    padding: 12px 14px;
    min-height: 74px;
    display: flex;
    align-items: center;
    gap: 10px;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.02);
    transition: transform 0.15s ease;
}
.limit-card:hover {transform: translateY(-2px);}
</style>
"""

MODELS = pd.DataFrame(
    [
        ("Naive (no change)", 33.74, 20.51, 37.06, 0.00, "baseline"),
        ("LSTM", 34.37, 21.31, 37.71, 1.84, "deep learning"),
        ("Gradient Boosting", 34.92, 22.43, 38.14, 3.49, "machine learning"),
        ("Random Forest", 36.15, 24.00, 39.34, 7.14, "machine learning"),
        ("Mean", 45.49, 30.95, 48.29, 34.82, "classical"),
        ("Drift", 46.91, 31.38, 50.67, 39.01, "classical"),
        ("Holt damped", 49.29, 30.42, 53.17, 46.06, "classical"),
        ("ARIMA(1,1,0)", 49.30, 32.84, 53.21, 46.10, "classical"),
        ("Holt", 54.40, 34.47, 58.64, 61.21, "classical"),
    ],
    columns=["Model", "MAE (mean)", "MAE (median)", "RMSE (mean)", "vs Naive %", "Family"],
)

CLASSIF = pd.DataFrame(
    [
        ("Logistic Regression", 0.685, 0.687, 0.754),
        ("Gradient Boosting", 0.680, 0.682, 0.750),
        ("Decision Tree", 0.604, 0.633, 0.745),
        ("Random Forest", 0.618, 0.633, 0.744),
        ("Baseline (majority)", 0.451, 0.500, 0.500),
    ],
    columns=["Model", "Accuracy", "Balanced accuracy", "ROC-AUC"],
)

CLASSIF_IMP = pd.Series(
    {
        "Progress already made at announcement": 0.241,
        "Industry": 0.125,
        "Promised cut": 0.023,
        "Reported (not estimated) data": 0.015,
        "Years to deadline": 0.014,
        "Base-year lag": 0.0,
        "Pre-announcement trend": -0.002,
    }
)

ICON_LEAF_LOGO = (
    "<svg width='46' height='36' viewBox='0 0 48 38' fill='none' xmlns='http://www.w3.org/2000/svg'>"
    "<path d='M24 34C24 22 33 10 44 6C42 19 34 30 24 34Z' fill='#2e7d46'/>"
    "<path d='M22 34C20 24 13 15 4 12C6 23 13 31 22 34Z' fill='#5aa16f'/>"
    "<path d='M24 34C26 24 32 16 40 11' stroke='#e8f3ea' stroke-width='1.5' stroke-linecap='round'/>"
    "<path d='M22 34C19 26 14 20 8 16' stroke='#e8f3ea' stroke-width='1.3' stroke-linecap='round'/>"
    "</svg>"
)

NAV_ITEMS = [
    ("Overview", "🏠  Overview"),
    ("Company explorer", "🏢  Company Explorer"),
    ("Model comparison", "📊  Model Comparison"),
    ("Do targets work?", "🎯  Do Targets Work?"),
    ("Promise vs progress", "📈  Promise vs Progress"),
    ("Data quality & limits", "🕒  Data Quality & Limits"),
]


@st.cache_data
def load_data():
    def read_csv(filename):
        # Keep cusip6 as string so leading zeros are preserved
        return pd.read_csv(DATA_DIR / filename, dtype={"cusip6": str})

    with open(DATA_DIR / "sigma.json", encoding="utf-8") as f:
        sigma = json.load(f)["sigma"]

    return (
        read_csv("panel.csv"),
        read_csv("firm.csv"),
        read_csv("firm_year.csv"),
        read_csv("targets_due.csv"),
        read_csv("targets_future.csv"),
        pd.read_csv(DATA_DIR / "event_study.csv"),
        sigma,
    )


def page_header(title, headline):
    st.markdown(
        f"<h1 class='page-title'>{title}</h1>"
        f"<div class='accent-line'></div>"
        f"<div class='finding-banner'>{headline}</div>",
        unsafe_allow_html=True,
    )


def finding_banner(text):
    st.markdown(f"<div class='finding-banner'>{text}</div>", unsafe_allow_html=True)


def kpi_card(col, label, value, sub="", icon="📊", value_color="#151b17"):
    sub_html = f"<div class='kpi-sub'>{sub}</div>" if sub else ""
    col.markdown(
        f"<div class='kpi-card'>"
        f"<div class='kpi-icon'>{icon}</div>"
        f"<div><div class='kpi-label'>{label}</div>"
        f"<div class='kpi-value' style='color:{value_color}'>{value}</div>{sub_html}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )


def style_chart(ax, title="", xlabel="", ylabel="", grid_axis="y"):
    ax.set_facecolor("white")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#d8e0d9")
    ax.spines["bottom"].set_color("#d8e0d9")
    ax.tick_params(colors="#434d46", labelsize=9.5)
    ax.grid(axis=grid_axis, color="#f0f4f0", linewidth=0.9)
    ax.set_axisbelow(True)
    if title:
        ax.set_title(title, loc="left", fontsize=10.8, fontweight="bold", color="#151b17", pad=10)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=9.5, color="#434d46")
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=9.5, color="#434d46")


def show_chart(fig):
    fig.patch.set_facecolor("white")
    fig.tight_layout(pad=1.2)
    st.pyplot(fig, width="stretch")
    plt.close(fig)


def render_sidebar():
    if "page" not in st.session_state:
        st.session_state.page = "Overview"

    with st.sidebar:
        st.markdown(
            f"<div class='sidebar-brand'>{ICON_LEAF_LOGO}"
            f"<div class='sidebar-brand-title'>Climate Targets</div></div>",
            unsafe_allow_html=True,
        )
        for key, label in NAV_ITEMS:
            btn_type = "primary" if st.session_state.page == key else "secondary"
            if st.button(label, key=f"nav_{key}", type=btn_type, width="stretch"):
                st.session_state.page = key
                st.rerun()

    return st.session_state.page


def render_overview(panel, firm, fy, due, fut):
    page_header(
        "Corporate Climate Targets",
        "Firms with a target cut emissions 4.3%; firms without one rose 24.5%.",
    )

    industries = ["All industries"] + sorted(fy.industry14title.dropna().unique())
    f1, f2, f3 = st.columns([1.4, 1.2, 1])
    industry = f1.selectbox("Industry", industries, key="ov_ind")
    yr_start, yr_end = f2.slider("Year range", 2016, 2024, (2016, 2024), key="ov_yrs")
    target_opt = f3.selectbox("Target group", ["Both", "Has target", "No target"], key="ov_tgt")

    fy_f = fy[fy.year.between(yr_start, yr_end)]
    panel_f = panel[panel.year.between(yr_start, yr_end)]
    firm_f = firm.copy()
    due_f, fut_f = due.copy(), fut.copy()

    if industry != "All industries":
        fy_f = fy_f[fy_f.industry14title == industry]
        panel_f = panel_f[panel_f.industry14title == industry]
        firm_f = firm_f[firm_f.industry14title == industry]
        due_f = due_f[due_f.industry14title == industry]
        fut_f = fut_f[fut_f.industry14title == industry]

    if target_opt == "Has target":
        firm_f = firm_f[firm_f.has_target == 1]
    elif target_opt == "No target":
        firm_f = firm_f[firm_f.has_target == 0]

    # Filter fy_f and panel_f to the selected target group when a single group is chosen
    if target_opt != "Both":
        allowed_ids = set(firm_f.cusip6)
        fy_f = fy_f[fy_f.cusip6.isin(allowed_ids)]
        panel_f = panel_f[panel_f.cusip6.isin(allowed_ids)]

    if yr_start == 2016 and yr_end == 2024:
        med_has = firm_f[firm_f.has_target == 1].chg.median()
        med_no = firm_f[firm_f.has_target == 0].chg.median()
    else:
        piv = panel_f.pivot(index="cusip6", columns="year", values="emis")
        if yr_start in piv.columns and yr_end in piv.columns:
            chg = (piv[yr_end] / piv[yr_start] - 1) * 100
            has_map = firm.set_index("cusip6").has_target
            med_has = chg[chg.index.map(has_map) == 1].median()
            med_no = chg[chg.index.map(has_map) == 0].median()
        else:
            med_has, med_no = np.nan, np.nan

    if target_opt == "Has target":
        med_text = f"{med_has:+.1f}%" if pd.notna(med_has) else "n/a"
    elif target_opt == "No target":
        med_text = f"{med_no:+.1f}%" if pd.notna(med_no) else "n/a"
    else:
        s1 = f"{med_has:+.1f}%" if pd.notna(med_has) else "n/a"
        s2 = f"{med_no:+.1f}%" if pd.notna(med_no) else "n/a"
        med_text = f"{s1} vs {s2}"

    n_checkable = len(due_f) + len(fut_f) if target_opt != "No target" else 0
    sub_targets = f"{len(due_f)} due · {len(fut_f):,} future" if target_opt != "No target" else "No-target firms"

    cols = st.columns(4, gap="medium")
    kpi_card(cols[0], "Companies", f"{fy_f.cusip6.nunique():,}", "In filtered sample", "🏢")
    kpi_card(cols[1], "Checkable targets", f"{n_checkable:,}", sub_targets, "🎯")
    kpi_card(cols[2], f"Median change ({yr_start}–{yr_end})", med_text, "Target vs no target", "📈")
    kpi_card(cols[3], "Best forecast", MODELS.loc[MODELS["MAE (mean)"].idxmin(), "Model"].split(" ")[0], "Beats ML & classical", "🏆")
    st.write("")

    trends = panel_f.copy()
    base = trends[trends.year == yr_start].set_index("cusip6").emis
    trends["idx"] = trends.emis / trends.cusip6.map(base) * 100
    trends["Group"] = trends.cusip6.map(firm.set_index("cusip6").has_target).map({1: "Has target", 0: "No target"})
    med_trends = trends.groupby(["year", "Group"]).idx.median().reset_index()

    left, right = st.columns([1.4, 1], gap="medium")
    with left:
        with st.container(border=True):
            fig, ax = plt.subplots(figsize=(6.8, 3.9))
            if yr_start <= 2021 and yr_end >= 2020:
                ax.axvspan(max(2019.6, yr_start), min(2021.4, yr_end), color="#e8eef5", alpha=0.7, label="COVID")
            for grp, color in [("Has target", GREEN), ("No target", RED)]:
                sub = med_trends[med_trends.Group == grp]
                if not sub.empty:
                    ax.plot(sub.year, sub.idx, marker="o", linewidth=2.4, markersize=5.5, color=color, label=grp)
            if not med_trends.empty:
                ax.set_xticks(sorted(med_trends.year.unique()))
            style_chart(ax, title="Target firms fell while others rose", ylabel=f"Index ({yr_start} = 100)")
            ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3, frameon=False, fontsize=9)
            show_chart(fig)

    with right:
        with st.container(border=True):
            sorted_m = MODELS.sort_values("MAE (mean)", ascending=False)
            colors = [GREY if m.startswith("Naive") else SAGE for m in sorted_m.Model]
            fig, ax = plt.subplots(figsize=(5.2, 3.9))
            bars = ax.barh(sorted_m.Model, sorted_m["MAE (mean)"], color=colors, height=0.6)
            for bar, val in zip(bars, sorted_m["MAE (mean)"]):
                ax.text(val + 0.8, bar.get_y() + bar.get_height() / 2, f"{val:.1f}", va="center", fontsize=8.5, color="#3f4a43")
            ax.set_xlim(0, 64)
            style_chart(ax, title="Naive forecast had the lowest error", xlabel="MAE (mean)", grid_axis="x")
            show_chart(fig)

    with st.expander("Method and caveats", expanded=False):
        st.markdown(
            f"- The full project dataset contains 19,052 unique targets; the bundled app tables hold "
            f"{len(due) + len(fut):,} targets with checkable Scope 1/2 outcomes ({len(due)} due, {len(fut):,} future).\n"
            "- The emissions gap is an association, not proof of cause.\n"
            f"- Only {fy.dropna(subset=['emis']).reported.mean():.0%} of non-missing firm-year emissions are "
            "company-reported; the rest are Trucost estimates."
        )

    st.write("")
    n1, n2, n3 = st.columns(3)
    if n1.button("🎯 Explore: Do Targets Work?", width="stretch"):
        st.session_state.page = "Do targets work?"
        st.rerun()
    if n2.button("📈 Explore: Promise vs Progress", width="stretch"):
        st.session_state.page = "Promise vs progress"
        st.rerun()
    if n3.button("📊 Explore: Model Comparison", width="stretch"):
        st.session_state.page = "Model comparison"
        st.rerun()


def _build_ml_training_data(panel):
    """Build lagged log-emissions features and industry codes from the balanced panel."""
    ind_cats = sorted(panel["industry14title"].dropna().unique())
    ind_map = {k: i for i, k in enumerate(ind_cats)}
    X_rows, y_rows = [], []
    for _, s in panel.groupby("cusip6"):
        y = s.sort_values("year")["log_emis"].values
        ind = ind_map.get(s["industry14title"].iloc[0], -1)
        n = len(y)
        for h in (1, 2, 3):
            for t in range(2, n - h):
                hist = y[: t + 1]
                X_rows.append(
                    [
                        y[t] - y[t - 1],
                        y[t - 1] - y[t - 2],
                        y[t] - hist.mean(),
                        hist.max() - hist.min(),
                        h,
                        ind,
                    ]
                )
                y_rows.append(y[t + h] - y[t])
    return np.asarray(X_rows, dtype=float), np.asarray(y_rows, dtype=float), ind_map


@st.cache_resource
def _get_rf_model(panel):
    from sklearn.ensemble import RandomForestRegressor

    X_tr, y_tr, ind_map = _build_ml_training_data(panel)
    mdl = RandomForestRegressor(n_estimators=120, min_samples_leaf=20, random_state=42, n_jobs=-1)
    mdl.fit(X_tr, y_tr)
    return mdl, ind_map


@st.cache_resource
def _get_gb_model(panel):
    from sklearn.ensemble import GradientBoostingRegressor

    X_tr, y_tr, ind_map = _build_ml_training_data(panel)
    mdl = GradientBoostingRegressor(n_estimators=150, max_depth=3, learning_rate=0.05, random_state=42)
    mdl.fit(X_tr, y_tr)
    return mdl, ind_map


@st.cache_resource
def _get_lstm_model(panel):
    seq_len = 3
    X_seq, y_seq = [], []
    for _, s in panel.groupby("cusip6"):
        y = s.sort_values("year")["log_emis"].values
        for t in range(seq_len - 1, len(y) - 1):
            X_seq.append(y[t - seq_len + 1 : t + 1] - y[t])
            y_seq.append(y[t + 1] - y[t])
    X_arr = np.asarray(X_seq, dtype=np.float32)
    y_arr = np.asarray(y_seq, dtype=np.float32)

    try:
        import torch
        import torch.nn as nn

        class _LSTMForecaster(nn.Module):
            def __init__(self):
                super().__init__()
                self.lstm = nn.LSTM(1, 16, batch_first=True)
                self.head = nn.Sequential(nn.Linear(16, 8), nn.ReLU(), nn.Linear(8, 1))

            def forward(self, x):
                _, (h, _) = self.lstm(x)
                return self.head(h[-1])

        torch.manual_seed(42)
        mdl = _LSTMForecaster()
        opt = torch.optim.Adam(mdl.parameters(), lr=0.005)
        loss_fn = nn.L1Loss()
        ds = torch.utils.data.TensorDataset(
            torch.tensor(X_arr).unsqueeze(-1), torch.tensor(y_arr).unsqueeze(-1)
        )
        dl = torch.utils.data.DataLoader(ds, batch_size=512, shuffle=True)
        mdl.train()
        for _ in range(8):
            for xb, yb in dl:
                opt.zero_grad()
                loss = loss_fn(mdl(xb), yb)
                loss.backward()
                opt.step()
        mdl.eval()
        return mdl, "torch"
    except ImportError:
        from sklearn.neural_network import MLPRegressor

        mdl = MLPRegressor(hidden_layer_sizes=(16, 8), max_iter=150, random_state=42)
        mdl.fit(X_arr, y_arr)
        return mdl, "mlp"


def _holt_numpy(y, n_steps, damped=False, alpha=0.4, beta=0.2, phi=0.85):
    """Lightweight Holt linear trend fallback when statsmodels is unavailable."""
    level = y[0]
    trend = y[1] - y[0]
    for val in y[1:]:
        prev_level = level
        damp_t = phi * trend if damped else trend
        level = alpha * val + (1 - alpha) * (prev_level + damp_t)
        trend = beta * (level - prev_level) + (1 - beta) * damp_t
    steps = np.arange(1, n_steps + 1, dtype=float)
    if damped:
        damp_sum = np.array([sum(phi**j for j in range(1, int(h) + 1)) for h in steps])
        return level + damp_sum * trend
    return level + steps * trend


def _ar1_diff_numpy(y, n_steps):
    """Lightweight ARIMA(1,1,0) with drift fallback via OLS on first differences."""
    diffs = np.diff(y)
    if len(diffs) < 2:
        return np.repeat(y[-1], n_steps)
    x_ar = diffs[:-1]
    y_ar = diffs[1:]
    A = np.column_stack([np.ones_like(x_ar), x_ar])
    intercept, phi = np.linalg.lstsq(A, y_ar, rcond=None)[0]
    phi = float(np.clip(phi, -0.95, 0.95))
    preds = []
    cur_level = y[-1]
    cur_diff = diffs[-1]
    for _ in range(n_steps):
        cur_diff = intercept + phi * cur_diff
        cur_level = cur_level + cur_diff
        preds.append(cur_level)
    return np.asarray(preds, dtype=float)


def forecast_emissions(model_name, emis_values, industry_title, n_steps, panel):
    """Predict future emissions index values for the chosen model.

    Returns (predictions_array, fallback_note_or_None).
    """
    if n_steps <= 0:
        return np.array([], dtype=float), None

    emis_arr = np.asarray(emis_values, dtype=float)
    last_v = float(emis_arr[-1])
    y = np.log(np.maximum(emis_arr, 1e-6))

    if model_name == "Naive (no change)":
        return np.repeat(last_v, n_steps), None

    if model_name == "Mean":
        return np.exp(np.repeat(y.mean(), n_steps)), None

    if model_name == "Drift":
        if len(y) < 2:
            return np.repeat(last_v, n_steps), "Fewer than 2 observations; fell back to Naive."
        slope = (y[-1] - y[0]) / (len(y) - 1)
        return np.exp(y[-1] + slope * np.arange(1, n_steps + 1)), None

    if model_name in ("Holt", "Holt damped"):
        if len(y) < 3:
            return np.repeat(last_v, n_steps), "Fewer than 3 observations; fell back to Naive."
        damped = model_name == "Holt damped"
        try:
            from statsmodels.tsa.holtwinters import ExponentialSmoothing

            fit = ExponentialSmoothing(y, trend="add", damped_trend=damped).fit()
            return np.exp(fit.forecast(n_steps)), None
        except Exception:
            return np.exp(_holt_numpy(y, n_steps, damped=damped)), None

    if model_name == "ARIMA(1,1,0)":
        if len(y) < 4:
            if len(y) >= 2:
                slope = (y[-1] - y[0]) / (len(y) - 1)
                return np.exp(y[-1] + slope * np.arange(1, n_steps + 1)), "Fewer than 4 observations; used Drift fallback."
            return np.repeat(last_v, n_steps), "Fewer than 2 observations; fell back to Naive."
        try:
            from statsmodels.tsa.arima.model import ARIMA

            fit = ARIMA(y, order=(1, 1, 0), trend="t").fit()
            return np.exp(fit.forecast(n_steps)), None
        except Exception:
            return np.exp(_ar1_diff_numpy(y, n_steps)), None

    if model_name in ("Random Forest", "Gradient Boosting"):
        if len(y) < 3:
            return np.repeat(last_v, n_steps), "Fewer than 3 observations; fell back to Naive."
        mdl, ind_map = _get_rf_model(panel) if model_name == "Random Forest" else _get_gb_model(panel)
        ind = ind_map.get(industry_title, -1)

        def _row_feats(hist, h):
            return np.array(
                [[hist[-1] - hist[-2], hist[-2] - hist[-3], hist[-1] - hist.mean(), hist.max() - hist.min(), h, ind]],
                dtype=float,
            )

        preds_log = []
        # Direct multi-horizon predictions for h=1..3 (matching backtest setup)
        direct_h = min(3, n_steps)
        for h in range(1, direct_h + 1):
            preds_log.append(float(y[-1] + mdl.predict(_row_feats(y, h))[0]))
        # Recursive 1-step-ahead rollout beyond 3 years
        hist = np.concatenate([y, preds_log])
        for _ in range(direct_h, n_steps):
            nxt = float(hist[-1] + mdl.predict(_row_feats(hist, 1))[0])
            preds_log.append(nxt)
            hist = np.append(hist, nxt)
        return np.exp(np.asarray(preds_log, dtype=float)), None

    if model_name == "LSTM":
        if len(y) < 3:
            return np.repeat(last_v, n_steps), "Fewer than 3 observations; fell back to Naive."
        mdl, backend = _get_lstm_model(panel)
        hist = y.copy()
        preds_log = []
        if backend == "torch":
            import torch

            with torch.no_grad():
                for _ in range(n_steps):
                    seq = (hist[-3:] - hist[-1]).astype(np.float32)
                    x_in = torch.tensor(seq).view(1, 3, 1)
                    delta = float(mdl(x_in).item())
                    nxt = float(hist[-1] + delta)
                    preds_log.append(nxt)
                    hist = np.append(hist, nxt)
        else:
            for _ in range(n_steps):
                seq = (hist[-3:] - hist[-1]).reshape(1, -1)
                delta = float(mdl.predict(seq)[0])
                nxt = float(hist[-1] + delta)
                preds_log.append(nxt)
                hist = np.append(hist, nxt)
        return np.exp(np.asarray(preds_log, dtype=float)), None

    return np.repeat(last_v, n_steps), None


def render_company_explorer(fy, due, fut, sigma, panel):
    page_header(
        "Company Explorer",
        "Search any firm, filter by target status, and see top vs worst target performers.",
    )

    # Build company master list with target flag from firm_year
    has_target_map = (fy.groupby("cusip6").ntarget.max() > 0).to_dict()
    companies = (
        fy.dropna(subset=["emis"])
        .drop_duplicates("cusip6")
        .sort_values("firmname_latest")[["cusip6", "firmname_latest", "industry14title"]]
        .copy()
    )
    companies["has_target"] = companies.cusip6.map(has_target_map).fillna(False)
    all_labels = dict(zip(companies.cusip6, companies.firmname_latest))

    with st.container(border=True):
        f1, f2, f3 = st.columns([1, 1.2, 1.3])
        tgt_filter = f1.selectbox("Target status", ["All companies", "Has target", "No target"], key="ce_tgt")
        ind_options = ["All industries"] + sorted(companies.industry14title.dropna().unique())
        ind_filter = f2.selectbox("Industry", ind_options, key="ce_ind")
        search_text = f3.text_input("Search company name", placeholder="Type name (e.g. Microsoft, Apple...)", key="ce_search")

        filtered = companies.copy()
        if tgt_filter == "Has target":
            filtered = filtered[filtered.has_target]
        elif tgt_filter == "No target":
            filtered = filtered[~filtered.has_target]
        if ind_filter != "All industries":
            filtered = filtered[filtered.industry14title == ind_filter]
        if search_text.strip():
            filtered = filtered[filtered.firmname_latest.str.contains(search_text.strip(), case=False, na=False)]

        if filtered.empty:
            st.warning("No companies match your search or filter. Try clearing the search box.")
            cid = None
        else:
            f_ids = list(filtered.cusip6)
            default_cid = next((c for c in f_ids if "MICROSOFT" in str(all_labels[c]).upper()), f_ids[0])
            s1, s2 = st.columns([1.2, 1.3])
            cid = s1.selectbox(
                f"Select company ({len(f_ids):,} matching)",
                f_ids,
                index=f_ids.index(default_cid),
                format_func=lambda k: all_labels[k],
            )
            other_ids = [c for c in all_labels if c != cid]
            compare_ids = s2.multiselect(
                "Compare with up to 2 companies",
                other_ids,
                max_selections=2,
                format_func=lambda k: all_labels[k],
            )

    if cid is not None:
        rows = fy[fy.cusip6 == cid]
        emissions = rows.dropna(subset=["emis"]).sort_values("year")
        group_name = rows.group.dropna().iloc[0] if rows.group.notna().any() else "n/a"
        first_yr = rows[rows.ntarget > 0].year.min()

        cols = st.columns(4)
        kpi_card(cols[0], "Industry", str(rows.industry14title.iloc[0]).split("(")[0][:22], "", "🏭")
        kpi_card(cols[1], "Data quality", f"{emissions.reported.mean():.0%}", "Company-reported years", "✅")
        kpi_card(cols[2], "Emission group", group_name, "Falling / Stable / Rising", "📉")
        kpi_card(cols[3], "First target", "None" if pd.isna(first_yr) else str(int(first_yr)), "", "🎯")
        st.write("")

        with st.container(border=True):
            c_mod, c_hor = st.columns([1.1, 1.4])
            selected_model = c_mod.selectbox(
                "Forecast model",
                MODELS["Model"].tolist(),
                index=0,
                key="ce_model",
                disabled=bool(compare_ids),
            )
            horizon = c_hor.slider("Forecast until", 2025, 2050, 2030, disabled=bool(compare_ids))
            fig, ax = plt.subplots(figsize=(10, 4.3))

            ax.plot(emissions.year, emissions.emis, color=BLUE, linewidth=2.2, label=all_labels[cid], zorder=2)
            rep = emissions[emissions.reported]
            est = emissions[~emissions.reported]
            ax.scatter(rep.year, rep.emis, color=BLUE, s=50, label="Company-reported", zorder=3)
            ax.scatter(est.year, est.emis, facecolor="white", edgecolor=BLUE, linewidth=1.8, s=50, label="Trucost estimate", zorder=3)

            for comp_id, comp_col in zip(compare_ids, [AMBER, GREEN]):
                c_em = fy[(fy.cusip6 == comp_id)].dropna(subset=["emis"]).sort_values("year")
                ax.plot(c_em.year, c_em.emis, color=comp_col, linewidth=2, linestyle="-.", label=all_labels[comp_id])

            fc_summary = None
            fc_note = None
            if not compare_ids:
                last_y = int(emissions.year.iloc[-1])
                last_v = float(emissions.emis.iloc[-1])
                steps = np.arange(1, horizon - last_y + 1)
                if len(steps):
                    f_years = last_y + steps
                    band = 1.96 * sigma * np.sqrt(steps)
                    ax.fill_between(f_years, last_v * np.exp(-band), last_v * np.exp(band), color=GREY, alpha=0.18, label="95% range")

                    ind_title = rows.industry14title.iloc[0] if "industry14title" in rows.columns else None
                    if selected_model in ("Random Forest", "Gradient Boosting", "LSTM"):
                        with st.spinner(f"Preparing {selected_model} forecast..."):
                            f_preds, fc_note = forecast_emissions(selected_model, emissions.emis.values, ind_title, len(steps), panel)
                    else:
                        f_preds, fc_note = forecast_emissions(selected_model, emissions.emis.values, ind_title, len(steps), panel)

                    if selected_model == "Naive (no change)":
                        ax.plot(np.concatenate([[last_y], f_years]), np.concatenate([[last_v], f_preds]), color=GREY, linestyle=":", linewidth=2.0, label="Naive forecast")
                    else:
                        ax.plot(np.concatenate([[last_y], f_years]), np.repeat(last_v, len(steps) + 1), color=GREY, linestyle=":", linewidth=1.3, alpha=0.8, label="Naive baseline")
                        ax.plot(np.concatenate([[last_y], f_years]), np.concatenate([[last_v], f_preds]), color=AMBER, linestyle="-", linewidth=2.2, label=f"{selected_model} forecast", zorder=4)
                        ax.scatter([f_years[-1]], [f_preds[-1]], color=AMBER, s=45, zorder=5)

                    end_val = float(f_preds[-1])
                    pct_vs_last = (end_val / last_v - 1.0) * 100.0
                    fc_summary = f"**{horizon} forecast ({selected_model}):** {end_val:.1f} ({pct_vs_last:+.1f}% vs {last_y})"

            targets = pd.concat([due[due.cusip6 == cid].assign(kind="due"), fut[fut.cusip6 == cid].assign(kind="future")])
            verdicts = []
            for _, t in targets.head(8).iterrows():
                goal = t.base_em * (1 + t.targetamount)
                if t.kind == "due":
                    ok = bool(t.met)
                    badge, color = ("Met", GREEN) if ok else ("Missed", RED)
                    detail = f"Deadline {int(t.targetyear)} · Actual {t.actual * 100:+.0f}%"
                else:
                    ok = bool(t.on_path)
                    badge, color = ("On path", GREEN) if ok else ("Behind", AMBER)
                    detail = f"Deadline {int(t.targetyear)} · {t.prob * 100:.0f}% chance"

                promise = f"{t.targetamount * 100:.0f}% from {int(t.baseyear)}"
                if not compare_ids:
                    ax.plot([t.baseyear, t.targetyear], [t.base_em, goal], color=color, linestyle="--", linewidth=1.4)
                    ax.plot(t.targetyear, goal, marker="*", markersize=11, color=color, linestyle="None")
                verdicts.append((badge, color, promise, detail, str(t.target_id)))

            chart_title = "Comparing company emissions paths" if compare_ids else f"{all_labels[cid]} emissions and target goals"
            style_chart(ax, title=chart_title, ylabel="Emissions index (2023 = 100)")
            ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3, frameon=False, fontsize=9)
            show_chart(fig)
            if fc_summary:
                st.caption(fc_summary + (f" · _{fc_note}_" if fc_note else ""))
            elif compare_ids:
                st.caption("Forecast is hidden while comparing multiple companies; clear the comparison to view model predictions.")

        if verdicts:
            st.subheader("Target verdicts")
            v_cols = st.columns(min(len(verdicts), 3))
            for i, (badge, color, promise, detail, _) in enumerate(verdicts):
                v_cols[i % len(v_cols)].markdown(
                    f"<div class='verdict-card'>"
                    f"<span class='verdict-badge' style='background:{color}'>{badge}</span>"
                    f"<div style='font-weight:700;color:#151b17'>{promise}</div>"
                    f"<div style='font-size:12.5px;color:#556159'>{detail}</div>"
                    f"</div>",
                    unsafe_allow_html=True,
                )
        else:
            st.info("No checkable % reduction targets for this company in our sample.")
    else:
        verdicts = []

    st.write("")
    st.subheader("Top 10 vs worst 10 performers against targets")
    all_targets = pd.concat([due.assign(Type="Due"), fut.assign(Type="Future")], ignore_index=True)
    all_targets["gap"] = all_targets["actual"] - all_targets["targetamount"]

    def format_leaderboard(df):
        return pd.DataFrame(
            {
                "Company": df["firmname_latest"],
                "Promised": df["targetamount"].map(lambda v: f"{v * 100:+.0f}%"),
                "Actual": df["actual"].map(lambda v: f"{v * 100:+.0f}%"),
                "Gap vs target": df["gap"].map(lambda v: f"{v * 100:+.1f} pts"),
                "Type": df["Type"],
            }
        )

    top10 = all_targets.sort_values("gap", ascending=True).drop_duplicates("cusip6").head(10)
    worst10 = all_targets.sort_values("gap", ascending=False).drop_duplicates("cusip6").head(10)

    lb_left, lb_right = st.columns(2, gap="medium")
    with lb_left:
        with st.container(border=True):
            st.markdown(f"<div style='font-weight:700;color:{GREEN};margin-bottom:6px'>🏆 Top 10 performers (ahead of target)</div>", unsafe_allow_html=True)
            st.dataframe(format_leaderboard(top10), hide_index=True, width="stretch")

    with lb_right:
        with st.container(border=True):
            st.markdown(f"<div style='font-weight:700;color:{RED};margin-bottom:6px'>⚠️ Worst 10 performers (behind target)</div>", unsafe_allow_html=True)
            st.dataframe(format_leaderboard(worst10), hide_index=True, width="stretch")

    st.caption("Gap = actual change minus promised cut (negative means ahead of target).")

    with st.expander("Method and caveats", expanded=False):
        st.markdown(
            f"- Naive forecast stays flat at the latest value; the grey band shows a random-walk 95% range (σ = {sigma:.3f}/yr).\n"
            "- Dashed lines connect each target's base year to its deadline goal (star)."
        )
        if verdicts:
            id_df = pd.DataFrame([{"Promise": p, "Detail": d, "Target record ID": tid} for _, _, p, d, tid in verdicts])
            st.dataframe(id_df, hide_index=True, width="stretch")


def render_model_comparison():
    page_header("Model Comparison", "Naive (no change) is the best forecast; no model beat it.")

    best = MODELS.loc[MODELS["MAE (mean)"].idxmin()]
    challenger = MODELS[MODELS.Model != best.Model].loc[lambda d: d["MAE (mean)"].idxmin()]
    classical = MODELS[MODELS.Family == "classical"]["vs Naive %"]

    cols = st.columns(3)
    kpi_card(cols[0], "Best model", best.Model.split(" ")[0], f"MAE {best['MAE (mean)']:.1f}", "🏆", GREY)
    kpi_card(cols[1], "Closest challenger", f"{challenger.Model} (+{challenger['vs Naive %']:.1f}%)", "Worse than Naive", "🥈")
    kpi_card(cols[2], "Classical models vs Naive", f"+{classical.min():.0f}% to +{classical.max():.0f}%", "Higher forecast error", "📉", RED)
    st.write("")

    family_colors = {"baseline": GREY, "deep learning": BLUE, "machine learning": AMBER, "classical": RED}
    c1, c2, c3 = st.columns([1.4, 1, 1])
    selected = c1.multiselect("Model families", list(family_colors), default=list(family_colors))
    metric = c2.radio("Metric", ["MAE (mean)", "MAE (median)", "RMSE (mean)"], horizontal=True)
    beat_only = c3.toggle("Show only models that beat Naive", value=False)

    filtered = MODELS[MODELS.Family.isin(selected)]
    if beat_only:
        filtered = filtered[filtered["vs Naive %"] < 0]

    if filtered.empty:
        st.info("No model beat Naive — emissions behave like a random walk.")
    else:
        sorted_df = filtered.sort_values(metric, ascending=False)
        bar_cols = [family_colors[f] for f in sorted_df.Family]
        fig, ax = plt.subplots(figsize=(9, 4.1))
        bars = ax.barh(sorted_df.Model, sorted_df[metric], color=bar_cols, height=0.62)
        for bar, val in zip(bars, sorted_df[metric]):
            ax.text(val + 0.6, bar.get_y() + bar.get_height() / 2, f"{val:.1f}", va="center", fontsize=9, color="#3f4a43")
        ax.set_xlim(0, sorted_df[metric].max() * 1.12)
        style_chart(ax, title="No machine-learning or classical model beat Naive", xlabel=metric, grid_axis="x")
        handles = [Patch(facecolor=family_colors[f], label=f) for f in selected if f in sorted_df.Family.values]
        if handles:
            ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=len(handles), frameon=False)
        show_chart(fig)

    st.markdown(
        "- 🎲 **Emissions behave like a random walk.**\n"
        "- 📊 **Estimated data is noisier than reported data.**\n"
        "- 📉 **COVID broke the trend.**"
    )

    with st.expander("Method and caveats (full table & model settings)", expanded=False):
        st.dataframe(
            MODELS.set_index("Model").style.format(
                {"MAE (mean)": "{:.2f}", "MAE (median)": "{:.2f}", "RMSE (mean)": "{:.2f}", "vs Naive %": "{:+.1f}"}
            ),
            width="stretch",
        )
        st.markdown(
            "- Train 2016–2021, test 2022–2024 across 1,772 balanced-panel companies.\n"
            "- LSTM: 16 units, last 3 years, one model per horizon, average of 3 runs, early stopping."
        )


def render_targets_work(panel, firm, es):
    med_t = firm[firm.has_target == 1].chg.median()
    med_nt = firm[firm.has_target == 0].chg.median()
    page_header("Do Targets Work?", f"Target firms changed {med_t:+.1f}% vs {med_nt:+.1f}% for non-target firms.")

    tab1, tab2, tab3 = st.tabs(["With vs without a target", "Event study", "Emission groups"])

    with tab1:
        ind_list = ["All industries"] + sorted(firm.industry14title.dropna().unique())
        sel_ind = st.selectbox("Filter by industry", ind_list, key="dtw_ind")
        firms = firm.copy() if sel_ind == "All industries" else firm[firm.industry14title == sel_ind].copy()
        firms["Group"] = firms.has_target.map({1: "Has a target", 0: "No target"})

        m_has = firms[firms.has_target == 1].chg.median()
        m_no = firms[firms.has_target == 0].chg.median()
        gap_val = m_has - m_no if pd.notna(m_has) and pd.notna(m_no) else np.nan

        finding_banner("Firms with a target had lower emissions growth across most industries.")
        cols = st.columns(3)
        kpi_card(cols[0], "Has a target (median)", f"{m_has:+.1f}%" if pd.notna(m_has) else "n/a", f"{(firms.has_target == 1).sum()} firms", "🌱", GREEN)
        kpi_card(cols[1], "No target (median)", f"{m_no:+.1f}%" if pd.notna(m_no) else "n/a", f"{(firms.has_target == 0).sum()} firms", "🏭", RED)
        kpi_card(cols[2], "Target gap", f"{gap_val:+.1f} pts" if pd.notna(gap_val) else "n/a", "Target minus no target", "⚖️")
        st.write("")

        left, right = st.columns([1, 1.35], gap="medium")
        with left:
            fig, ax = plt.subplots(figsize=(5.2, 4.5))
            groups = [firms[firms.has_target == 1].chg.dropna(), firms[firms.has_target == 0].chg.dropna()]
            bp = ax.boxplot(groups, tick_labels=["Has a target", "No target"], showfliers=False, patch_artist=True, widths=0.45)
            for box, col in zip(bp["boxes"], [GREEN, RED]):
                box.set_facecolor(col)
                box.set_alpha(0.75)
                box.set_edgecolor(col)
            for med in bp["medians"]:
                med.set_color("#151b17")
                med.set_linewidth(1.8)
            ax.set_ylim(-150, 250)
            style_chart(ax, title="Target firms had lower median change", ylabel="2016–2024 change (%)")
            show_chart(fig)

        with right:
            igap = (
                firm.groupby(["industry14title", "has_target"])
                .chg.median()
                .unstack()
                .rename(columns={0: "No target", 1: "Has target"})
                .dropna()
            )
            igap["gap"] = igap["Has target"] - igap["No target"]
            igap = igap.sort_values("gap", ascending=False)
            igap.index = [
                n.replace("Manufacturing", "Mfg").replace(" and ", " & ")
                for n in igap.index
            ]

            fig, ax = plt.subplots(figsize=(7.0, 4.5))
            bar_cols = [GREEN if g < 0 else RED for g in igap.gap]
            ax.barh(igap.index, igap.gap, color=bar_cols, height=0.62)
            ax.axvline(0, color="#d8e0d9", linewidth=1)
            ax.tick_params(axis="y", labelsize=8.5)
            style_chart(ax, title="Target firms did better in almost every industry", grid_axis="x")
            ax.text(0.0, -0.14, "← Target firms did better", transform=ax.transAxes, fontsize=8.5, color=GREEN, fontweight="bold")
            ax.text(1.0, -0.14, "Target firms did worse →", transform=ax.transAxes, ha="right", fontsize=8.5, color=RED, fontweight="bold")
            show_chart(fig)

        st.caption("Association, not causation.")

    with tab2:
        finding_banner("After a target, emissions fell; the comparison group kept rising.")
        fig, ax = plt.subplots(figsize=(9, 4.1))
        for col_name, color in [("Companies with a target", GREEN), ("Placebo (no target)", RED)]:
            ax.plot(es["k"], es[col_name], marker="o", linewidth=2.3, color=color, label=col_name)
        ax.axvline(0, linestyle=":", color=GREY)
        ax.set_xticks(es["k"])
        style_chart(ax, title="Emissions fell after target adoption while placebo firms rose", xlabel="Years since first target", ylabel="Median change (%)")
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2, frameon=False)
        show_chart(fig)
        st.caption("Few firms remain beyond year 4, so the far end is less reliable.")

    with tab3:
        finding_banner("Most firms stayed stable, and having a target did not guarantee falling emissions.")
        grouped = firm.dropna(subset=["group"])
        cols = st.columns(3)
        icons = {"Falling": "📉", "Stable": "➖", "Rising": "📈"}
        for col, gname in zip(cols, ["Falling", "Stable", "Rising"]):
            sub = grouped[grouped.group == gname]
            kpi_card(
                col,
                f"{gname} ({len(sub) / len(grouped):.0%})",
                f"{sub.slope.median():+.1f}%/yr",
                f"{sub.has_target.mean():.0%} have a target",
                icons[gname],
                GROUP_COLORS[gname],
            )
        st.write("")

        years = list(range(2016, 2025))
        piv = panel.pivot_table(index="cusip6", columns="year", values="log_emis")
        rel = piv.sub(piv[2016], axis=0) * 100
        g_med = rel.join(grouped.set_index("cusip6").group, how="inner").groupby("group")[years].median().T

        fig, ax = plt.subplots(figsize=(9, 4.0))
        for gname, color in GROUP_COLORS.items():
            if gname in g_med.columns:
                ax.plot(years, g_med[gname], marker="o", linewidth=2.2, color=color, label=gname)
        ax.set_xticks(years)
        style_chart(ax, title="Three distinct emissions paths from 2016 to 2024", ylabel="Change since 2016 (%)")
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=3, frameon=False)
        show_chart(fig)

    with st.expander("Method and caveats", expanded=False):
        st.markdown(
            "- Larger, higher-profile firms are more likely to adopt targets and report data.\n"
            "- In the event study, only ~29% of firm-year emissions are company-reported; source switches can create jumps.\n"
            "- Emission groups were formed using K-Means (3 clusters) on yearly trend, volatility, and total change."
        )


def render_promise_vs_progress(due, fut):
    page_header(
        "Promise vs Progress",
        f"{due.met.mean():.1%} of due targets were met; {fut.on_path.mean():.1%} of future targets are on a straight-line path.",
    )
    tab1, tab2, tab3 = st.tabs(["Targets already due", "Future targets", "Will a target be on course?"])

    with tab1:
        min_yr, max_yr = int(due.targetyear.min()), int(due.targetyear.max())
        d1, d2 = st.columns([1.2, 1])
        yr_lo, yr_hi = d1.slider("Deadline year range", min_yr, max_yr, (min_yr, max_yr), key="due_yrs")
        due_inds = ["All industries"] + sorted(due.industry14title.dropna().unique())
        due_ind = d2.selectbox("Industry", due_inds, key="due_ind")

        due_f = due[due.targetyear.between(yr_lo, yr_hi)].copy()
        if due_ind != "All industries":
            due_f = due_f[due_f.industry14title == due_ind]

        cols = st.columns(4)
        kpi_card(cols[0], "Targets checked", f"{len(due_f)}", f"{due_f.cusip6.nunique()} companies", "🎯")
        kpi_card(cols[1], "Met", f"{due_f.met.mean():.1%}" if len(due_f) else "n/a", "", "✅", GREEN)
        kpi_card(cols[2], "Median promised cut", f"{due_f.difficulty.median() * 100:.0f}%" if len(due_f) else "n/a", "", "📉")
        kpi_card(cols[3], "Median actual change", f"{due_f.actual.median() * 100:.0f}%" if len(due_f) else "n/a", "", "📊")
        st.write("")

        if len(due_f) >= 3:
            due_f["Difficulty"] = pd.qcut(due_f.difficulty.rank(method="first"), 3, labels=["Easy", "Medium", "Hard"])
            diff_sum = due_f.groupby("Difficulty", observed=True).met.mean().reset_index()
            due_f["Deadline"] = np.where(due_f.targetyear.isin([2020, 2021]), "2020–21 (COVID)", "Other years")
            cov_sum = due_f.groupby("Deadline").met.mean().reset_index()

            left, right = st.columns(2, gap="medium")
            with left:
                with st.container(border=True):
                    fig, ax = plt.subplots(figsize=(5.5, 3.8))
                    vals = diff_sum.met * 100
                    bars = ax.bar(diff_sum.Difficulty, vals, color=BLUE, width=0.5)
                    for b, v in zip(bars, vals):
                        ax.text(b.get_x() + b.get_width() / 2, v + 2.0, f"{v:.0f}%", ha="center", fontsize=9)
                    ax.set_ylim(0, max(vals.max() * 1.24, 15))
                    style_chart(ax, title="Target difficulty vs success", ylabel="% met")
                    show_chart(fig)

            with right:
                with st.container(border=True):
                    fig, ax = plt.subplots(figsize=(5.5, 3.8))
                    vals = cov_sum.met * 100
                    bars = ax.bar(cov_sum.Deadline, vals, color=AMBER, width=0.45)
                    for b, v in zip(bars, vals):
                        ax.text(b.get_x() + b.get_width() / 2, v + 2.0, f"{v:.0f}%", ha="center", fontsize=9)
                    ax.set_ylim(0, max(vals.max() * 1.24, 15))
                    style_chart(ax, title="COVID deadlines vs other years", ylabel="% met")
                    show_chart(fig)
        else:
            st.info("Select a wider range or industry to view breakdown charts.")

        st.caption("Harder targets were not clearly met more often.")

    with tab2:
        horizons = ["All horizons", "2025-29", "2030", "2031-49", "2050+"]
        fut_inds = ["All industries"] + sorted(fut.industry14title.dropna().unique())
        f1, f2, f3 = st.columns(3)
        sel_h = f1.selectbox("Target horizon", horizons, key="fut_h")
        fut_ind = f2.selectbox("Industry", fut_inds, key="fut_ind")
        fut_status = f3.selectbox("Progress status", ["All targets", "On path only", "Behind only"], key="fut_stat")

        fut_f = fut if sel_h == "All horizons" else fut[fut.horizon == sel_h]
        if fut_ind != "All industries":
            fut_f = fut_f[fut_f.industry14title == fut_ind]
        if fut_status == "On path only":
            fut_f = fut_f[fut_f.on_path]
        elif fut_status == "Behind only":
            fut_f = fut_f[~fut_f.on_path]

        g1, g2 = st.columns(2)
        kpi_card(g1, "Optimistic (straight-line)", f"{fut_f.on_path.mean():.1%} on path" if len(fut_f) else "n/a", f"{len(fut_f):,} future targets", "☀️", GREEN)
        kpi_card(g2, "Pessimistic (random walk)", f"{fut_f.prob.median():.1%} median chance" if len(fut_f) else "n/a", f"{fut_f.achieved.mean():.1%} already achieved" if len(fut_f) else "", "🎲", AMBER)
        st.write("")

        order = ["2025-29", "2030", "2031-49", "2050+"]
        ht = (
            fut_f.groupby("horizon")
            .agg(targets=("prob", "size"), promised=("targetamount", "median"), so_far=("actual", "median"), on_path=("on_path", "mean"), prob=("prob", "median"))
            .reindex([h for h in order if h in fut_f.horizon.unique()])
            .reset_index()
        )

        if len(fut_f):
            left, right = st.columns(2, gap="medium")
            with left:
                with st.container(border=True):
                    fig, ax = plt.subplots(figsize=(5.5, 4.0))
                    ax.hist(fut_f.prob * 100, bins=20, color=GREEN, edgecolor="white")
                    style_chart(ax, title="Low random-walk odds for most targets", xlabel="Chance of success (%)", ylabel="Targets")
                    show_chart(fig)

            with right:
                with st.container(border=True):
                    fig, ax = plt.subplots(figsize=(5.5, 4.0))
                    x = np.arange(len(ht))
                    w = 0.36
                    ax.bar(x - w / 2, ht.promised * 100, width=w, color=BLUE, label="Promised")
                    ax.bar(x + w / 2, ht.so_far * 100, width=w, color=GREEN, label="Achieved so far")
                    ax.axhline(0, color="#d8e0d9", linewidth=1)
                    ax.set_xticks(x)
                    ax.set_xticklabels(ht.horizon)
                    style_chart(ax, title="Progress lags behind promises", ylabel="Median %")
                    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2, frameon=False)
                    show_chart(fig)

            with st.expander("Target horizon breakdown table", expanded=False):
                show = ht.rename(columns={"horizon": "Target year", "targets": "Targets", "promised": "Promised", "so_far": "Achieved so far", "on_path": "On path", "prob": "Median chance"})
                st.dataframe(show.style.format({"Promised": "{:.0%}", "Achieved so far": "{:.0%}", "On path": "{:.0%}", "Median chance": "{:.0%}"}), hide_index=True, width="stretch")
        else:
            st.info("No future targets match the selected filters.")

    with tab3:
        best_c = CLASSIF.loc[CLASSIF["ROC-AUC"].idxmax()]
        base_c = CLASSIF[CLASSIF.Model.str.startswith("Baseline")].iloc[0]
        finding_banner(f"{best_c.Model} predicts on-course targets best ({best_c.Accuracy:.1%} accuracy vs {base_c.Accuracy:.1%} baseline).")

        clf_choice = st.selectbox("Inspect classifier", CLASSIF.Model.tolist(), key="clf_sel")
        clf_row = CLASSIF[CLASSIF.Model == clf_choice].iloc[0]
        c_cols = st.columns(3)
        kpi_card(c_cols[0], "Accuracy", f"{clf_row.Accuracy:.1%}", f"Baseline: {base_c.Accuracy:.1%}", "🎯")
        kpi_card(c_cols[1], "Balanced accuracy", f"{clf_row['Balanced accuracy']:.1%}", clf_choice, "⚖️")
        kpi_card(c_cols[2], "ROC-AUC", f"{clf_row['ROC-AUC']:.3f}", "Higher is better", "📈", BLUE)
        st.write("")

        imp = CLASSIF_IMP.sort_values().reset_index()
        imp.columns = ["Feature", "Importance"]
        with st.container(border=True):
            fig, ax = plt.subplots(figsize=(8.5, 3.8))
            ax.barh(imp.Feature, imp.Importance, color=AMBER, height=0.58)
            style_chart(ax, title="Progress already made at announcement matters most", xlabel="Drop in ROC-AUC when shuffled", grid_axis="x")
            show_chart(fig)

        with st.expander("Full classifier comparison table", expanded=False):
            st.dataframe(CLASSIF.set_index("Model"), width="stretch")

    with st.expander("Method and caveats", expanded=False):
        st.markdown(
            "- Straight-line assumes steady annual cuts from base year to deadline; random-walk assumes no trend.\n"
            "- Trucost Scope 1+2 coverage may differ slightly from an individual target's exact boundary.\n"
            "- Classifier trained on targets announced ≤ 2020 (328) and tested on ≥ 2021 (723) using announcement-time features."
        )


def render_data_quality(fy):
    rep_share = fy.dropna(subset=["emis"]).reported.mean()
    page_header("Data Quality & Limits", f"Only {rep_share:.0%} of the data is company-reported; the rest are estimates.")

    dq1, dq2 = st.columns([1.3, 1])
    dq_inds = ["All industries"] + sorted(fy.industry14title.dropna().unique())
    dq_ind = dq1.selectbox("Filter by industry", dq_inds, key="dq_ind")
    dq_yr_lo, dq_yr_hi = dq2.slider("Year range", 2016, 2024, (2016, 2024), key="dq_yrs")

    fy_f = fy[fy.year.between(dq_yr_lo, dq_yr_hi)]
    if dq_ind != "All industries":
        fy_f = fy_f[fy_f.industry14title == dq_ind]
    non_missing = fy_f.dropna(subset=["emis"])
    filtered_rep = non_missing.reported.mean() if len(non_missing) else np.nan

    cols = st.columns(3)
    kpi_card(cols[0], "Company-reported share", f"{filtered_rep:.0%}" if pd.notna(filtered_rep) else "n/a", f"{len(non_missing):,} firm-years", "📄", BLUE)
    kpi_card(cols[1], "Reporting firms with a target", "569 of 580", "Non-target firms mostly estimated", "🏢")
    kpi_card(cols[2], "Jump when source switches", "38%", "Median shift at source change", "⚠️", AMBER)
    st.write("")

    rep_by_yr = non_missing.groupby("year").reported.mean().reset_index()
    with st.container(border=True):
        fig, ax = plt.subplots(figsize=(9, 3.6))
        vals = rep_by_yr.reported * 100
        bars = ax.bar(rep_by_yr.year, vals, color=BLUE, width=0.55)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 1.2, f"{v:.0f}%", ha="center", fontsize=8.5, color="#3f4a43")
        ax.set_xticks(rep_by_yr.year)
        if len(vals):
            ax.set_ylim(0, max(vals.max() * 1.25, 15))
        style_chart(ax, title="Most firm-years rely on Trucost estimates", ylabel="% company-reported")
        show_chart(fig)

    st.subheader("Target gap by data type")
    st.markdown("The target gap is clear in the full sample but not in the smaller reported-only and estimated-only samples.")

    rob = pd.DataFrame(
        [
            ("All companies (1,772)", "−4.3%", "+24.5%", "−35.8 (−45.3 to −26.3)", "< 0.001"),
            ("Mostly company-reported (580)", "−15.2%", "+23.1% (n = 11)", "−32.9 (−75.2 to 9.3)", "0.19"),
            ("Estimated only (762)", "+38.5%", "+25.2%", "+4.8 (−9.5 to 19.2)", "0.16"),
        ],
        columns=["Sample", "With target", "Without target", "Same-industry effect", "p (Mann-Whitney)"],
    )

    sample_choice = st.radio("View sample", ["All companies", "Company-reported only", "Estimated only"], horizontal=True)
    idx_map = {"All companies": 0, "Company-reported only": 1, "Estimated only": 2}
    sel_row = rob.iloc[idx_map[sample_choice]]
    s_cols = st.columns(3)
    kpi_card(s_cols[0], "With target", sel_row["With target"], sel_row["Sample"], "🌱")
    kpi_card(s_cols[1], "Without target", sel_row["Without target"], sel_row["Sample"], "🏭")
    eff_color = GREEN if sel_row["Same-industry effect"].startswith("−") else RED
    kpi_card(s_cols[2], "Same-industry gap", sel_row["Same-industry effect"].split(" ")[0], f"p = {sel_row['p (Mann-Whitney)']}", "⚖️", eff_color)
    st.write("")

    def color_gap(val):
        if str(val).startswith("−"):
            return f"color: {GREEN}; font-weight: 700"
        if str(val).startswith("+"):
            return f"color: {RED}; font-weight: 700"
        return ""

    st.dataframe(rob.style.map(color_gap, subset=["Same-industry effect"]), hide_index=True, width="stretch")

    st.subheader("Key limits")
    limits = [
        ("🔍", "Public-disclosure bias: 'no target' means none was found publicly."),
        ("🇺🇸", "US-listed Russell 3000 only; company size is not controlled."),
        ("📏", "Emissions is an index (2023 = 100), showing trends, not tonnes."),
        ("⚖️", "Balanced panel favours large, transparent firms with 9 years of data."),
        ("🦠", "Test window is only three years and COVID distorts it."),
        ("🔗", "Findings show association and prediction, not causation."),
    ]
    for row_start in (0, 3):
        l_cols = st.columns(3)
        for col, (ico, txt) in zip(l_cols, limits[row_start : row_start + 3]):
            col.markdown(
                f"<div class='limit-card'><span style='font-size:20px'>{ico}</span>"
                f"<span style='font-size:13px;color:#262e29'>{txt}</span></div>",
                unsafe_allow_html=True,
            )
        st.write("")

    with st.expander("Sources, coverage & licence (Method and caveats)", expanded=False):
        st.markdown(
            "- **Emissions:** the bundled firm-year data combine company-reported observations and "
            "Trucost estimates. The original project analysis reports that 29% of non-missing "
            "firm-year observations are company-reported.\n"
            "- **Climate targets:** target records retain their `target_id` and source URL fields; "
            "consult the record-level source URL for the original commitment.\n"
            "- **Project data licence:** the supplied project README states **CC BY-NC, academic use only**. "
            "Confirm the underlying provider terms before redistributing raw emissions or target data; "
            "the project README alone does not establish sublicensing rights.\n"
            "- **Citation:** Aldy, J. E., Toffel, M. W., Bretl, A., Hanjani, C., et al. (2026). "
            "*Salata Institute Corporate Climate Targets Database*. Harvard University, Harvard Dataverse. "
            "https://doi.org/10.7910/DVN/0OYPRG. Emissions indices: Trucost (S&P Global), provided with permission. "
            "The emissions columns and company identifiers are licensed CC BY-NC 4.0 (non-commercial academic use)."
        )


def main():
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    if not (DATA_DIR / "panel.csv").exists():
        st.error("Data folder is empty. Run `python prepare_data.py` once, then restart the app.")
        st.stop()

    panel, firm, fy, due, fut, es, sigma = load_data()
    page = render_sidebar()

    pages = {
        "Overview": lambda: render_overview(panel, firm, fy, due, fut),
        "Company explorer": lambda: render_company_explorer(fy, due, fut, sigma, panel),
        "Model comparison": render_model_comparison,
        "Do targets work?": lambda: render_targets_work(panel, firm, es),
        "Promise vs progress": lambda: render_promise_vs_progress(due, fut),
        "Data quality & limits": lambda: render_data_quality(fy),
    }
    pages[page]()


if __name__ == "__main__":
    main()
