"""
A/B Testing & Marketing Campaign Analysis
Dataset : Kaggle - "Marketing A/B Testing" (faviovaz/marketing-ab-testing)
Tools   : Python, SQL (SQLite), SciPy, Matplotlib, Seaborn
"""
import os, sqlite3
import numpy as np, pandas as pd
import matplotlib.pyplot as plt, seaborn as sns
from scipy import stats

OUT = "outputs"; os.makedirs(OUT, exist_ok=True)
DAYS = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
sns.set_theme(style="whitegrid")
C = {"ad": "#2E86AB", "psa": "#F18F01"}

# ---------- 1. LOAD DATA ----------
def load_data():
    try:
        import kagglehub
        path = kagglehub.dataset_download("faviovaz/marketing-ab-testing")
        df = pd.read_csv(os.path.join(path, "marketing_AB.csv"))
        print("Loaded Kaggle dataset.")
        return df
    except Exception as e:
        print(f"Kaggle download unavailable ({type(e).__name__}); using simulated data with the same schema.")
        rng = np.random.default_rng(42); n = 100_000
        g = rng.choice(["ad", "psa"], n, p=[0.96, 0.04])
        ads = np.clip(rng.lognormal(2.4, 1.0, n).astype(int), 1, 500)
        p = np.where(g == "ad", 0.0255, 0.0179) * (1 + 0.15*np.log1p(ads)/np.log1p(50))
        return pd.DataFrame({"user id": np.arange(n), "test group": g,
            "converted": rng.random(n) < p, "total ads": ads,
            "most ads day": rng.choice(DAYS, n), "most ads hour": rng.integers(0, 24, n)})

df = load_data()

# ---------- 2. CLEAN ----------
df = df.drop(columns=[c for c in df.columns if c.startswith("Unnamed")], errors="ignore")
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
df = df.drop_duplicates("user_id").dropna()
df["converted"] = df["converted"].astype(int)
print(f"Clean rows: {len(df):,}")

# ---------- 3. SQL ANALYSIS ----------
con = sqlite3.connect(":memory:"); df.to_sql("ab_data", con, index=False)
summary = pd.read_sql("""SELECT test_group, COUNT(*) AS users, SUM(converted) AS conversions,
    ROUND(100.0*SUM(converted)/COUNT(*),2) AS conversion_rate_pct
    FROM ab_data GROUP BY test_group""", con)
by_day = pd.read_sql("""SELECT most_ads_day AS day, test_group,
    100.0*SUM(converted)/COUNT(*) AS rate FROM ab_data GROUP BY 1,2""", con)
by_hour = pd.read_sql("""SELECT most_ads_hour AS hour, test_group,
    100.0*SUM(converted)/COUNT(*) AS rate FROM ab_data GROUP BY 1,2""", con)
print("\n", summary.to_string(index=False))

# ---------- 4. HYPOTHESIS TESTS ----------
ad, psa = df[df.test_group == "ad"], df[df.test_group == "psa"]
p_ad, p_psa = ad.converted.mean(), psa.converted.mean()
lift = (p_ad - p_psa) / p_psa * 100

# Chi-square test (conversion is categorical)
table = pd.crosstab(df.test_group, df.converted)
chi2, p_chi, _, _ = stats.chi2_contingency(table)

# 95% CI for difference in proportions
se = np.sqrt(p_ad*(1-p_ad)/len(ad) + p_psa*(1-p_psa)/len(psa))
ci = (p_ad - p_psa - 1.96*se, p_ad - p_psa + 1.96*se)

# Welch t-test (continuous metric: total ads seen)
t, p_t = stats.ttest_ind(ad.total_ads, psa.total_ads, equal_var=False)

verdict = "SIGNIFICANT - reject H0" if p_chi < 0.05 else "NOT significant - fail to reject H0"
report = f"""A/B TEST RESULTS
H0: conversion rate of ad group = PSA group | H1: they differ (alpha = 0.05)

Ad group conversion   : {p_ad:.2%}  (n={len(ad):,})
PSA group conversion  : {p_psa:.2%}  (n={len(psa):,})
Relative lift         : {lift:+.1f}%
95% CI (difference)   : [{ci[0]:.2%}, {ci[1]:.2%}]
Chi-square            : chi2={chi2:.2f}, p={p_chi:.4g}  -> {verdict}
Welch t-test (ads/user): t={t:.2f}, p={p_t:.4g}

RECOMMENDATION: {"Scale the ad campaign - it converts significantly better than PSA." if p_chi < 0.05 and p_ad > p_psa else "No clear winner - collect more data before deciding."}
"""
print(report); open(f"{OUT}/summary.txt", "w").write(report)

# ---------- 5. DASHBOARD ----------
fig = plt.figure(figsize=(18, 11)); fig.patch.set_facecolor("white")
gs = fig.add_gridspec(3, 3, height_ratios=[0.45, 1, 1], hspace=0.45, wspace=0.3)
fig.suptitle("A/B Testing & Marketing Campaign Dashboard", fontsize=22, fontweight="bold", y=0.98)

# KPI cards
kpis = [("Users analysed", f"{len(df):,}"), ("Ad conversion", f"{p_ad:.2%}"),
        ("PSA conversion", f"{p_psa:.2%}"), ("Relative lift", f"{lift:+.1f}%")]
ax = fig.add_subplot(gs[0, :]); ax.axis("off")
for i, (k, v) in enumerate(kpis):
    x = 0.02 + i*0.245
    ax.add_patch(plt.Rectangle((x, 0.05), 0.22, 0.9, color="#F3F6F9", transform=ax.transAxes))
    ax.text(x+0.11, 0.62, v, ha="center", fontsize=24, fontweight="bold", color="#1B4965", transform=ax.transAxes)
    ax.text(x+0.11, 0.22, k, ha="center", fontsize=12, color="gray", transform=ax.transAxes)

# Conversion by group
ax = fig.add_subplot(gs[1, 0])
rates = [p_ad*100, p_psa*100]; bars = ax.bar(["Ad", "PSA"], rates, color=[C["ad"], C["psa"]])
ax.bar_label(bars, fmt="%.2f%%", fontweight="bold"); ax.set_title("Conversion Rate by Group"); ax.set_ylabel("%")

# CI of difference
ax = fig.add_subplot(gs[1, 1])
d = (p_ad-p_psa)*100
ax.errorbar(d, 0, xerr=[[d-ci[0]*100], [ci[1]*100-d]], fmt="o", color="#1B4965", capsize=8, lw=2, ms=10)
ax.axvline(0, color="red", ls="--"); ax.set_yticks([]); ax.set_xlabel("Ad - PSA (percentage points)")
ax.set_title(f"95% CI of Difference\n(chi-square p = {p_chi:.3g})")

# Funnel-style counts
ax = fig.add_subplot(gs[1, 2])
table.rename(columns={0: "Not converted", 1: "Converted"}).plot(kind="bar", stacked=True, ax=ax,
    color=["#CAD2C5", "#52796F"], rot=0); ax.set_title("Users: Converted vs Not"); ax.set_xlabel("")

# By day
ax = fig.add_subplot(gs[2, 0])
sns.barplot(data=by_day, x="day", y="rate", hue="test_group", order=DAYS, palette=C, ax=ax)
ax.set_title("Conversion by Day of Week"); ax.set_xlabel(""); ax.set_ylabel("%")
ax.set_xticks(range(7)); ax.set_xticklabels([d[:3] for d in DAYS])

# By hour
ax = fig.add_subplot(gs[2, 1:])
sns.lineplot(data=by_hour, x="hour", y="rate", hue="test_group", palette=C, marker="o", ax=ax)
ax.set_title("Conversion by Hour of Day"); ax.set_ylabel("%"); ax.set_xticks(range(0, 24))

plt.savefig(f"{OUT}/dashboard.png", dpi=150, bbox_inches="tight"); plt.close()
print(f"Saved {OUT}/dashboard.png and {OUT}/summary.txt")
